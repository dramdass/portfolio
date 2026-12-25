"""Check tracked Markdown's relative inline links and explicit/heading anchors offline."""
import re
import subprocess
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
tracked = set(subprocess.check_output(['git', '-C', str(ROOT), 'ls-files', '-z']).decode().strip('\0').split('\0'))

def anchors(path):
    body = path.read_text()
    result = set(re.findall(r'<a\s+(?:name|id)=["\']([^"\']+)', body))
    seen = {}
    for title in re.findall(r'^#{1,6}\s+(.+?)\s*$', body, re.M):
        slug = re.sub(r'[^\w\- ]', '', title.lower().replace('`', '')).replace(' ', '-')
        count = seen.get(slug, 0)
        seen[slug] = count + 1
        result.add(slug if not count else f'{slug}-{count}')
    return result

errors = []
count = 0
for filename in sorted(tracked):
    if not filename.endswith('.md'):
        continue
    source = ROOT / filename
    fenced = False
    for line_no, line in enumerate(source.read_text().splitlines(), 1):
        if line.lstrip().startswith(('```', '~~~')):
            fenced = not fenced
        if fenced:
            continue
        for match in re.finditer(r'\]\(([^\s)]+)\)', line):
            url = urlsplit(match.group(1))
            if url.scheme or url.netloc:
                continue
            target = (source.parent / unquote(url.path)).resolve() if url.path else source
            if not target.is_relative_to(ROOT):
                errors.append(f'{filename}:{line_no}: outside repository: {match.group(1)}')
                continue
            rel = target.relative_to(ROOT).as_posix()
            if rel not in tracked and not any(x.startswith(rel + '/') for x in tracked):
                errors.append(f'{filename}:{line_no}: missing tracked target: {match.group(1)}')
            elif url.fragment and target.suffix == '.md' and unquote(url.fragment) not in anchors(target):
                errors.append(f'{filename}:{line_no}: missing heading/anchor: {match.group(1)}')
            count += 1
if errors:
    raise SystemExit('\n'.join(errors))
print(f'Checked {count} relative Markdown links and heading anchors')
