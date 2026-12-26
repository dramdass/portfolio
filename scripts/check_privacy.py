"""Scan tracked public portfolio files (text and PDF) for private paths, codenames, or secret patterns."""
from pathlib import Path
import re
import subprocess
import zlib

ROOT = Path(__file__).resolve().parents[1]
TEXT_EXTS = (
    '.md', '.html', '.js', '.mjs', '.css', '.yml', '.yaml', '.json',
    '.py', '.toml', '.sh', '.txt', '.svg', '.dot',
)

# FORBIDDEN_PATTERNS_BEGIN
FORBIDDEN = [
    ('local path', re.compile(r'(?:/Users/|/home/|(?i:C:[\\/]Users[\\/]))')),
    (
        'private codename',
        re.compile(
            r'(?i)(?<![A-Za-z0-9_-])(?:'
            r'project[-_\s]+champagne|sommelier|steward|token-factory|task-router|'
            r'tool-swap-bench|cairn|keel|modelplane-private'
            r')(?![A-Za-z0-9_-])'
        ),
    ),
    ('private rate', re.compile(r'\$500/hr')),
    ('private key header', re.compile(r'-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----')),
    (
        'credential token',
        re.compile(
            r'\b(?:'
            r'sk-(?:ant|proj)-[A-Za-z0-9_-]{10,}|'
            r'gh[pousr]_[A-Za-z0-9]{20,}|'
            r'github_pat_[A-Za-z0-9_]{20,}|'
            r'AKIA[0-9A-Z]{16}|'
            r'xox[baprs]-[A-Za-z0-9-]{10,}'
            r')\b'
        ),
    ),
]
# FORBIDDEN_PATTERNS_END

PDF_STREAM_RE = re.compile(rb'stream\r?\n(.*?)\r?\n?endstream', re.S)
PDF_TJ_ARRAY_RE = re.compile(r'\[(.*?)\]\s*TJ', re.S)
PDF_LITERAL_STR_RE = re.compile(r'\(((?:\\.|[^\\()])*)\)')
PDF_HEX_UTF16_RE = re.compile(rb'<(feff(?:[0-9a-fA-F]{4})+)>', re.I)


def _unescape_pdf_literal(text: str) -> str:
    return re.sub(r'\\([\\()])', r'\1', text)


def _is_text_file(rel: str, data: bytes) -> bool:
    if rel.endswith(TEXT_EXTS):
        return True
    return b'\x00' not in data[:8192]


def scan_text(rel: str, text: str) -> list[str]:
    hits: list[str] = []
    in_pattern_block = False
    is_self = rel == 'scripts/check_privacy.py'
    is_replay_test = rel == 'demos/engineering-replays/scripts/test-replays.mjs'
    for line_no, line in enumerate(text.splitlines(), 1):
        if is_self:
            stripped = line.strip()
            if stripped == '# FORBIDDEN_PATTERNS_BEGIN':
                in_pattern_block = True
                continue
            if stripped == '# FORBIDDEN_PATTERNS_END':
                in_pattern_block = False
                continue
            if in_pattern_block:
                continue
        if is_replay_test and re.match(r'^\s*assert\.doesNotMatch\(', line):
            continue
        for label, pattern in FORBIDDEN:
            match = pattern.search(line)
            if match:
                hits.append(f'{rel}:{line_no}: forbidden {label}: {match.group(0)!r}')
    return hits


def _decompress_stream(raw: bytes) -> bytes | None:
    for candidate, wbits in (
        (raw, zlib.MAX_WBITS),
        (raw.rstrip(b'\r\n'), zlib.MAX_WBITS),
        (raw, -zlib.MAX_WBITS),
    ):
        try:
            return zlib.decompress(candidate, wbits)
        except zlib.error:
            continue
    return None


def _extract_pdf_tj_text(stream_text: str) -> list[str]:
    extracted: list[str] = []
    for array_match in PDF_TJ_ARRAY_RE.finditer(stream_text):
        parts = [_unescape_pdf_literal(m.group(1)) for m in PDF_LITERAL_STR_RE.finditer(array_match.group(1))]
        if parts:
            extracted.append(''.join(parts))
    return extracted


def scan_pdf_bytes(rel: str, data: bytes) -> list[str]:
    hits: list[str] = []
    seen: set[tuple[str, str, str]] = set()

    def _scan_chunk(source: str, text: str) -> None:
        for label, pattern in FORBIDDEN:
            match = pattern.search(text)
            if match:
                key = (source, label, match.group(0))
                if key not in seen:
                    seen.add(key)
                    hits.append(f'{rel} ({source}): forbidden {label}: {match.group(0)!r}')

    _scan_chunk('raw/metadata', data.decode('latin-1', errors='replace'))
    for hex_match in PDF_HEX_UTF16_RE.finditer(data):
        try:
            decoded = bytes.fromhex(hex_match.group(1).decode('ascii')).decode('utf-16-be', errors='replace')
            _scan_chunk('utf16-metadata', decoded)
        except ValueError:
            pass
    for idx, match in enumerate(PDF_STREAM_RE.finditer(data), 1):
        raw_stream = match.group(1)
        decompressed = _decompress_stream(raw_stream)
        payload = decompressed if decompressed is not None else raw_stream
        stream_text = payload.decode('latin-1', errors='replace')
        _scan_chunk(f'stream#{idx}', stream_text)
        utf8_text = payload.decode('utf-8', errors='replace')
        if utf8_text != stream_text:
            _scan_chunk(f'stream#{idx}', utf8_text)
        tj_lines = _extract_pdf_tj_text(stream_text)
        if tj_lines:
            _scan_chunk(f'stream#{idx}:TJ', '\n'.join(tj_lines))
    return hits


def scan_repo(root: Path = ROOT) -> tuple[int, list[str]]:
    raw = subprocess.check_output(['git', '-C', str(root), 'ls-files', '-z']).decode().strip('\0')
    tracked = [rel for rel in raw.split('\0') if rel]
    hits: list[str] = []
    scanned = 0
    for rel in sorted(tracked):
        path = root / rel
        if not path.is_file():
            continue
        data = path.read_bytes()
        if rel.lower().endswith('.pdf'):
            scanned += 1
            hits.extend(scan_pdf_bytes(rel, data))
            continue
        if not _is_text_file(rel, data):
            continue
        scanned += 1
        hits.extend(scan_text(rel, data.decode('utf-8', errors='replace')))
    return scanned, hits


def main() -> int:
    scanned, hits = scan_repo(ROOT)
    if hits:
        raise SystemExit('\n'.join(hits))
    print(f'Privacy scan clean across {scanned} tracked files')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
