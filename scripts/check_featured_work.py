"""Validate featured-work.json (schema, URL allowlist, and local portfolio file parity)."""
import json
from pathlib import Path
import re
import subprocess
import sys
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
# The site's validator (dramdass-site worker/featured-work.js) is the reference for these limits.
MAX_MANIFEST_BYTES = 65536
BLANK_RE = re.compile(r'[\s\ufeff]*\Z')
VALID_CATEGORIES = {'production', 'home_only', 'benchmark', 'research'}
VALID_LAB_TONES = {'default', 'featured', 'measured'}
VALID_LAB_VISUALS = {'zpc', 'atif-cohort', 'modelplane-cutover', 'replays', 'atlas', 'fpl'}
LAB_HREF_RE = re.compile(r'/labs/[a-z0-9/_-]*(?:#[a-z0-9_-]+)?\Z')
PORTFOLIO_BLOB_PREFIX = 'https://github.com/dramdass/portfolio/blob/main/'
ALLOWED_EXTERNAL_PREFIXES = (
    'https://github.com/dramdass/',
    'https://github.com/modelplaneai/',
    'https://github.com/OutcomeRouter/',
    'https://github.com/thinking-machines-lab/',
    'https://modelplane.ai/',
    'https://www.upbound.io/',
    'https://blogs.vmware.com/',
    'https://docs.tako.com/',
)
SAFE_INTERNAL_RE = re.compile(r'/(?!/)[a-z0-9/_-]*?(?:#[a-z0-9_-]+)?\Z')
ID_RE = re.compile(r'[a-z0-9][a-z0-9-]{0,47}\Z')
UNSAFE_HREF_CHARS_RE = re.compile(r'[\s\ufeff\x00-\x1f\x7f\\]|%(?:2e|2f|5c)', re.IGNORECASE)


def _js_length(val: str) -> int:
    """JavaScript counts UTF-16 code units, not code points."""
    return len(val.encode('utf-16-le', errors='surrogatepass')) // 2


def _is_nonempty_str(val, max_len: int) -> bool:
    return isinstance(val, str) and not BLANK_RE.match(val) and _js_length(val) <= max_len


def _reject_constant(value: str):
    raise ValueError(f'{value} is not valid JSON')


def load_manifest(path: Path) -> tuple[object, list[str]]:
    """Read the manifest, rejecting what the site's size cap and JSON.parse reject."""
    raw = path.read_bytes()
    if len(raw) > MAX_MANIFEST_BYTES:
        return None, [f'{path.name} exceeds {MAX_MANIFEST_BYTES} bytes']
    try:
        return json.loads(raw.decode('utf-8'), parse_constant=_reject_constant), []
    except ValueError as exc:
        return None, [f'{path.name} is not valid JSON: {exc}']


def _normalize_external_url(href: str) -> str | None:
    if not href.startswith('https://') or UNSAFE_HREF_CHARS_RE.search(href):
        return None
    parsed = urlsplit(href)
    if parsed.scheme != 'https' or not parsed.netloc or not parsed.hostname:
        return None
    if parsed.username is not None or parsed.password is not None:
        return None
    path = parsed.path or '/'
    segments = path.split('/')
    if '..' in segments or '.' in segments:
        return None
    if UNSAFE_HREF_CHARS_RE.search(unquote(path)):
        return None
    try:
        port = parsed.port
    except ValueError:
        return None
    host = parsed.hostname.lower()
    if ':' in host:
        host = f'[{host}]'
    netloc = f'{host}:{port}' if port is not None and port != 443 else host
    return f'https://{netloc}{path}'


def _is_safe_internal_href(href: str, pattern: re.Pattern[str]) -> bool:
    return (
        isinstance(href, str)
        and bool(href)
        and not UNSAFE_HREF_CHARS_RE.search(href)
        and '..' not in href
        and '//' not in href
        and pattern.fullmatch(href) is not None
    )


def validate_featured_work(data: object, root: Path | None = ROOT) -> list[str]:
    errors: list[str] = []
    if not isinstance(data, dict):
        return ['featured-work.json root must be a JSON object']
    if data.get('schema') != 'dramdass/featured-work-v1':
        errors.append(f'unexpected schema: {data.get("schema")!r}')
    items = data.get('items')
    if not isinstance(items, list) or not (1 <= len(items) <= 20):
        errors.append('items must be a list of 1..20 entries')
        return errors

    tracked: set[str] | None = None
    if root is not None and (root / '.git').exists():
        raw = subprocess.check_output(['git', '-C', str(root), 'ls-files', '-z']).decode().strip('\0')
        tracked = {rel for rel in raw.split('\0') if rel}

    seen_ids: set[str] = set()
    home_count = 0
    for idx, item in enumerate(items):
        if not isinstance(item, dict):
            errors.append(f'items[{idx}] must be an object')
            continue
        item_id = item.get('id')
        if not isinstance(item_id, str) or not ID_RE.fullmatch(item_id):
            errors.append(f'items[{idx}] invalid id: {item_id!r}')
        elif item_id in seen_ids:
            errors.append(f'duplicate item id: {item_id!r}')
        else:
            seen_ids.add(item_id)

        cat = item.get('category')
        if cat not in VALID_CATEGORIES:
            errors.append(f'{item_id}: invalid category {cat!r}')
        featured = item.get('featured_on_home')
        if not isinstance(featured, bool):
            errors.append(f'{item_id}: featured_on_home must be bool')
        elif featured:
            home_count += 1
            if not _is_nonempty_str(item.get('kicker'), 120):
                errors.append(f'{item_id}: missing or invalid kicker')
        elif 'kicker' in item and not _is_nonempty_str(item['kicker'], 120):
            errors.append(f'{item_id}: invalid optional kicker')

        if not _is_nonempty_str(item.get('title'), 120):
            errors.append(f'{item_id}: invalid title')
        if not _is_nonempty_str(item.get('stat'), 80):
            errors.append(f'{item_id}: invalid stat')
        if not _is_nonempty_str(item.get('builder'), 600):
            errors.append(f'{item_id}: invalid builder copy')
        for opt, limit in (('portfolio_kicker', 80), ('portfolio_title', 120), ('portfolio_builder', 700), ('overview', 300), ('deep', 400)):
            if opt in item and not _is_nonempty_str(item[opt], limit):
                errors.append(f'{item_id}: invalid optional {opt}')

        links = item.get('links')
        if not isinstance(links, list) or not (1 <= len(links) <= 8):
            errors.append(f'{item_id}: links must be a list of 1..8 entries')
            continue
        for l_idx, link in enumerate(links):
            if not isinstance(link, dict):
                errors.append(f'{item_id}.links[{l_idx}] must be object')
                continue
            if not _is_nonempty_str(link.get('label'), 60):
                errors.append(f'{item_id}.links[{l_idx}] invalid label')
            href = link.get('href')
            if not isinstance(href, str) or not href or _js_length(href) > 250 or UNSAFE_HREF_CHARS_RE.search(href):
                errors.append(f'{item_id}.links[{l_idx}] invalid href')
                continue
            if href.startswith('https://'):
                normalized = _normalize_external_url(href)
                if normalized is None or not any(normalized.startswith(prefix) for prefix in ALLOWED_EXTERNAL_PREFIXES):
                    errors.append(f'{item_id}.links[{l_idx}] non-allowlisted external URL: {href}')
                elif normalized.startswith(PORTFOLIO_BLOB_PREFIX) and tracked is not None:
                    rel = normalized[len(PORTFOLIO_BLOB_PREFIX):]
                    if rel not in tracked:
                        errors.append(f'{item_id}.links[{l_idx}] missing portfolio file: {rel}')
            elif not _is_safe_internal_href(href, SAFE_INTERNAL_RE):
                errors.append(f'{item_id}.links[{l_idx}] disallowed href: {href}')
            if 'external' in link and not isinstance(link['external'], bool):
                errors.append(f'{item_id}.links[{l_idx}] external must be bool')
            if 'min_depth' in link and (type(link['min_depth']) is not int or link['min_depth'] not in (1, 2, 3)):
                errors.append(f'{item_id}.links[{l_idx}] min_depth must be 1, 2, or 3')

    if home_count < 1 or home_count > 6:
        errors.append(f'featured_on_home count must be 1..6, got {home_count}')

    if 'featured_labs' in data:
        labs = data['featured_labs']
        if not isinstance(labs, list) or not (1 <= len(labs) <= 4):
            errors.append('featured_labs must be a list of 1..4 entries')
        else:
            seen_labs: set[str] = set()
            for idx, lab in enumerate(labs):
                if not isinstance(lab, dict):
                    errors.append(f'featured_labs[{idx}] must be an object')
                    continue
                lid = lab.get('id')
                if not isinstance(lid, str) or not ID_RE.fullmatch(lid) or lid in seen_labs:
                    errors.append(f'featured_labs[{idx}] invalid or duplicate id: {lid!r}')
                else:
                    seen_labs.add(lid)
                lhref = lab.get('href')
                if not isinstance(lhref, str) or _js_length(lhref) > 200 or not _is_safe_internal_href(lhref, LAB_HREF_RE):
                    errors.append(f'featured_labs[{idx}] disallowed href: {lhref!r}')
                if lab.get('tone') not in VALID_LAB_TONES:
                    errors.append(f'featured_labs[{idx}] invalid tone: {lab.get("tone")!r}')
                if lab.get('visual') not in VALID_LAB_VISUALS:
                    errors.append(f'featured_labs[{idx}] invalid visual: {lab.get("visual")!r}')
                for field, limit in (('tag', 60), ('title', 120), ('summary', 320), ('footer', 80)):
                    if not _is_nonempty_str(lab.get(field), limit):
                        errors.append(f'featured_labs[{idx}] invalid {field}')
                if 'deep' in lab and not _is_nonempty_str(lab['deep'], 240):
                    errors.append(f'featured_labs[{idx}] invalid deep')

    if 'deep_highlights' in data:
        highlights = data['deep_highlights']
        if not isinstance(highlights, list) or not (1 <= len(highlights) <= 6):
            errors.append('deep_highlights must be a list of 1..6 entries')
        else:
            for idx, entry in enumerate(highlights):
                if not isinstance(entry, dict) or not _is_nonempty_str(entry.get('title'), 80) or not _is_nonempty_str(entry.get('body'), 500):
                    errors.append(f'deep_highlights[{idx}] invalid entry')
    return errors


def main() -> int:
    path = ROOT / 'featured-work.json'
    if not path.is_file():
        print('ERROR: missing featured-work.json', file=sys.stderr)
        return 1
    data, errors = load_manifest(path)
    errors = errors or validate_featured_work(data, ROOT)
    if errors:
        for err in errors:
            print(f'ERROR: {err}', file=sys.stderr)
        return 1
    home_n = sum(1 for i in data['items'] if i.get('featured_on_home'))
    highlights_n = len(data.get('deep_highlights', []))
    print(f'Verified featured-work.json ({len(data["items"])} items, {home_n} featured on home, {highlights_n} deep highlights)')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
