"""Scan tracked public portfolio files for private paths, codenames, or secret patterns."""
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCAN_EXTS = ('.md', '.html', '.js', '.svg', '.dot')

FORBIDDEN = [
    ('local path', re.compile(r'/Users/')),
    (
        'private codename',
        re.compile(
            r'(?i)(?<![A-Za-z0-9_-])(?:'
            r'project-champagne|sommelier|steward|token-factory|task-router|'
            r'tool-swap-bench|cairn|keel|modelplane-private'
            r')(?![A-Za-z0-9_-])'
        ),
    ),
    ('private rate', re.compile(r'\$500/hr')),
    ('private key header', re.compile(r'-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----')),
    (
        'credential token',
        re.compile(r'\b(?:sk-ant-[A-Za-z0-9_-]{10,}|ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|AKIA[0-9A-Z]{16})\b'),
    ),
]


def main() -> int:
    tracked = subprocess.check_output(['git', '-C', str(ROOT), 'ls-files', '-z']).decode().strip('\0').split('\0')
    hits = []
    scanned = 0
    for rel in sorted(tracked):
        if not rel.endswith(SCAN_EXTS):
            continue
        scanned += 1
        path = ROOT / rel
        for line_no, line in enumerate(path.read_text(encoding='utf-8', errors='replace').splitlines(), 1):
            for label, pattern in FORBIDDEN:
                match = pattern.search(line)
                if match:
                    hits.append(f'{rel}:{line_no}: forbidden {label}: {match.group(0)!r}')
    if hits:
        raise SystemExit('\n'.join(hits))
    print(f'Privacy scan clean across {scanned} tracked files')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
