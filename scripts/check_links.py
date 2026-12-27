"""Check tracked Markdown and HTML relative links, URI schemes, and explicit/heading anchors offline."""
import html
from pathlib import Path
import re
import subprocess
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
ALLOWED_SCHEMES = {'http', 'https', 'mailto'}

MD_LINK_RE = re.compile(r'\]\((?:<([^>]+)>|([^\s)]+))(?:\s+(?:"[^"]*"|\'[^\']*\'))?\)')
MD_REF_DEF_RE = re.compile(r'^\s*\[[^\]]+\]:\s*(?:<([^>]+)>|(\S+))')
MD_AUTOLINK_RE = re.compile(r'(?<!\()<([a-zA-Z][a-zA-Z0-9+.-]*:[^>\s]+)>')
HTML_LINK_RE = re.compile(r'\b(?:href|src)\s*=\s*(?:"([^"]*)"|\'([^\']*)\'|([^\s"\'=<>`]+))', re.I)
OPEN_BACKTICK_FENCE_RE = re.compile(r'^\s*(`{3,})[^`]*$')
OPEN_TILDE_FENCE_RE = re.compile(r'^\s*(~{3,}).*$')
HEADING_RE = re.compile(r'^#{1,6}\s+(.+?)\s*$')
ID_NAME_RE = re.compile(r'<[a-zA-Z0-9:-]+[^>]*\b(?:name|id)=["\']([^"\']+)')


def iter_markdown_lines(text: str):
    """Yield (1-based line_no, line) for lines outside fenced code blocks."""
    fence_char: str | None = None
    fence_len = 0
    for line_no, line in enumerate(text.splitlines(), 1):
        if fence_char is None:
            m = OPEN_BACKTICK_FENCE_RE.match(line) or OPEN_TILDE_FENCE_RE.match(line)
            if m:
                marker = m.group(1)
                fence_char = marker[0]
                fence_len = len(marker)
                continue
            yield line_no, line
        else:
            if re.match(rf'^\s*{re.escape(fence_char)}{{{fence_len},}}\s*$', line):
                fence_char = None
                fence_len = 0


def anchors(path: Path) -> set[str]:
    body = path.read_text(encoding='utf-8')
    if path.suffix == '.md':
        result: set[str] = set()
        seen: dict[str, int] = {}
        for _, line in iter_markdown_lines(body):
            result.update(ID_NAME_RE.findall(line))
            heading = HEADING_RE.match(line)
            if heading:
                title = heading.group(1)
                slug = re.sub(r'[^\w\- ]', '', title.lower().replace('`', '')).replace(' ', '-')
                count = seen.get(slug, 0)
                seen[slug] = count + 1
                result.add(slug if not count else f'{slug}-{count}')
        return result
    return set(ID_NAME_RE.findall(body))


def _parsed_scheme(raw_url: str) -> tuple[str, str]:
    stripped = raw_url.strip()
    url = urlsplit(stripped)
    normalized = re.sub(r'[\x00-\x1f]+', '', html.unescape(stripped)).strip()
    decoded = urlsplit(normalized)
    scheme = (decoded.scheme or url.scheme).lower()
    netloc = decoded.netloc or url.netloc
    return scheme, netloc


def _has_symlink_component(start: Path, rel_parts: tuple[str, ...]) -> bool:
    """Return True if any lexical path component traversed from start is a symlink."""
    cur = start
    for part in rel_parts:
        if part in ('', '.'):
            continue
        cur = cur / part
        if cur.is_symlink():
            return True
    return False


def check_target(
    filename: str,
    line_no: int,
    raw_url: str,
    source: Path,
    errors: list[str],
    root: Path = ROOT,
    tracked: set[str] | None = None,
) -> bool:
    scheme, netloc = _parsed_scheme(raw_url)
    if scheme:
        if scheme not in ALLOWED_SCHEMES:
            errors.append(f'{filename}:{line_no}: disallowed URI scheme {scheme!r}: {raw_url}')
            return True
        return False
    if netloc:
        errors.append(f'{filename}:{line_no}: disallowed protocol-relative URL: {raw_url}')
        return True
    url = urlsplit(raw_url.strip())
    if raw_url.strip().startswith('/'):
        errors.append(f'{filename}:{line_no}: root-relative local link outside checkout: {raw_url}')
        return True
    resolved_root = root.resolve()
    try:
        rel_source = source.relative_to(root)
    except ValueError:
        rel_source = source.resolve().relative_to(resolved_root)
    if _has_symlink_component(resolved_root, rel_source.parts):
        errors.append(f'{filename}:{line_no}: symlink source path not permitted: {raw_url}')
        return True
    source_dir = resolved_root / rel_source.parent
    rel_target_path = Path(unquote(url.path)) if url.path else None
    if rel_target_path is not None and _has_symlink_component(source_dir, rel_target_path.parts):
        errors.append(f'{filename}:{line_no}: symlink target not permitted: {raw_url}')
        return True
    raw_target = (source_dir / rel_target_path) if rel_target_path is not None else (resolved_root / rel_source)
    target = raw_target.resolve()
    if not target.is_relative_to(resolved_root):
        errors.append(f'{filename}:{line_no}: outside repository: {raw_url}')
        return True
    if raw_target.is_symlink():
        errors.append(f'{filename}:{line_no}: symlink target not permitted: {raw_url}')
        return True
    rel = target.relative_to(resolved_root).as_posix()
    tracked_set = tracked if tracked is not None else set()
    if rel != '.' and rel not in tracked_set and not any(x.startswith(rel + '/') for x in tracked_set):
        errors.append(f'{filename}:{line_no}: missing tracked target: {raw_url}')
    elif url.fragment and target.is_file() and target.suffix in {'.md', '.html'} and unquote(url.fragment) not in anchors(target):
        errors.append(f'{filename}:{line_no}: missing heading/anchor: {raw_url}')
    return True


def check_repo(root: Path = ROOT) -> tuple[int, list[str]]:
    raw = subprocess.check_output(['git', '-C', str(root), 'ls-files', '-z']).decode().strip('\0')
    tracked = {rel for rel in raw.split('\0') if rel}
    resolved_root = root.resolve()
    errors: list[str] = []
    count = 0
    for filename in sorted(tracked):
        if not filename.endswith(('.md', '.html')):
            continue
        source = root / filename
        if source.is_symlink() or _has_symlink_component(resolved_root, Path(filename).parts):
            errors.append(f'{filename}: tracked symlink not permitted')
            continue
        text = source.read_text(encoding='utf-8')
        is_md = filename.endswith('.md')
        lines = iter_markdown_lines(text) if is_md else enumerate(text.splitlines(), 1)
        for line_no, line in lines:
            if is_md:
                for match in MD_LINK_RE.finditer(line):
                    target_url = match.group(1) or match.group(2)
                    if check_target(filename, line_no, target_url, source, errors, root, tracked):
                        count += 1
                ref_match = MD_REF_DEF_RE.match(line)
                if ref_match:
                    ref_url = ref_match.group(1) or ref_match.group(2)
                    if check_target(filename, line_no, ref_url, source, errors, root, tracked):
                        count += 1
                for match in MD_AUTOLINK_RE.finditer(line):
                    if check_target(filename, line_no, match.group(1), source, errors, root, tracked):
                        count += 1
            for match in HTML_LINK_RE.finditer(line):
                html_url = match.group(1) or match.group(2) or match.group(3)
                if check_target(filename, line_no, html_url, source, errors, root, tracked):
                    count += 1
    return count, errors


def main() -> int:
    count, errors = check_repo(ROOT)
    if errors:
        raise SystemExit('\n'.join(errors))
    print(f'Checked {count} relative Markdown/HTML links and anchors')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
