"""Verify the advertised immutable site asset hashes against the repository bytes."""
import hashlib
import re
from pathlib import Path

bundle = Path(__file__).resolve().parents[1] / 'demos' / 'engineering-replays'
expected = {
    'static/assets/engineering-replays.js',
    'static/assets/engineering-replays.css',
    'scripts/test-replays.mjs',
}
rows = re.findall(r'\|\s*\[[^\]]+\]\(([^)]*)\)\s*\|\s*`([a-f0-9]{64})`\s*\|', (bundle/'README.md').read_text(encoding='utf-8'))
if len(rows) != len(expected) or {name for name, _ in rows} != expected:
    raise SystemExit('Replay hash table must name each expected asset exactly once')
for name, digest in rows:
    actual = hashlib.sha256((bundle/name).read_bytes()).hexdigest()
    if actual != digest:
        raise SystemExit(f'Replay hash mismatch: {name}; expected {digest}, got {actual}')
print('Verified all three advertised replay SHA-256 digests')
