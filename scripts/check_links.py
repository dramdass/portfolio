"""Check tracked Markdown and HTML relative links and explicit/heading anchors offline."""
import re
import subprocess
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
tracked = set(subprocess.check_output(['git', '-C', str(ROOT), 'ls-files', '-z']).decode().strip('\0').split('\0'))

MD_LINK_RE = re.compile(r'\]\(([^\s)]+)(?:\s+(?:"[^"]*"|\'[^\']*\'))?\)')
HTML_LINK_RE = re.compile(r'\b(?:href|src)=(["\'])([^"\']+)\1')


def anchors(path):
    body = path.read_text()
    result = set(re.findall(r'<[a-zA-Z0-9:-]+[^>]*\b(?:name|id)=["\']([^"\']+)', body))
    if path.suffix == '.md':
        seen = {}
        for title in re.findall(r'^#{1,6}\s+(.+?)\s*$', body, re.M):
            slug = re.sub(r'[^\w\- ]', '', title.lower().replace('`', '')).replace(' ', '-')
            count = seen.get(slug, 0)
            seen[slug] = count + 1
            result.add(slug if not count else f'{slug}-{count}')
    return result


def check_target(filename, line_no, raw_url, source, errors):
    url = urlsplit(raw_url)
    if url.scheme or url.netloc:
        return False
    if raw_url.startswith('/'):
        errors.append(f'{filename}:{line_no}: root-relative local link outside checkout: {raw_url}')
        return True
    target = (source.parent / unquote(url.path)).resolve() if url.path else source
    if not target.is_relative_to(ROOT):
        errors.append(f'{filename}:{line_no}: outside repository: {raw_url}')
        return True
    rel = target.relative_to(ROOT).as_posix()
    if rel not in tracked and not any(x.startswith(rel + '/') for x in tracked):
        errors.append(f'{filename}:{line_no}: missing tracked target: {raw_url}')
    elif url.fragment and target.suffix in {'.md', '.html'} and unquote(url.fragment) not in anchors(target):
        errors.append(f'{filename}:{line_no}: missing heading/anchor: {raw_url}')
    return True


errors = []
count = 0
for filename in sorted(tracked):
    if not filename.endswith(('.md', '.html')):
        continue
    source = ROOT / filename
    fenced = False
    is_md = filename.endswith('.md')
    for line_no, line in enumerate(source.read_text().splitlines(), 1):
        if is_md and line.lstrip().startswith(('```', '~~~')):
            fenced = not fenced
        if fenced:
            continue
        if is_md:
            for match in MD_LINK_RE.finditer(line):
                if check_target(filename, line_no, match.group(1), source, errors):
                    count += 1
        for match in HTML_LINK_RE.finditer(line):
            if check_target(filename, line_no, match.group(2), source, errors):
                count += 1
if errors:
    raise SystemExit('\n'.join(errors))
print(f'Checked {count} relative Markdown/HTML links and anchors')
