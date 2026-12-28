"""Scan tracked public portfolio files (text and PDF) for private paths, codenames, or secret patterns."""
import errno
import html
import os
from pathlib import Path
import re
import stat
import subprocess
import sys
import zlib

ROOT = Path(__file__).resolve().parents[1]
MAX_FILE_BYTES = 32 * 1024 * 1024
MAX_STREAM_BYTES = 16 * 1024 * 1024
MAX_TOTAL_DECOMPRESSED_BYTES = 64 * 1024 * 1024
MAX_BFRANGE_SPAN = 65536
ZERO_WIDTH_RE = re.compile('[\u00ad\u200b\u200c\u200d\u2060\ufeff]')
UTF16_BOMS = (b'\xff\xfe', b'\xfe\xff')

TEXT_EXTS = (
    '.md', '.html', '.js', '.mjs', '.css', '.yml', '.yaml', '.json',
    '.py', '.toml', '.sh', '.txt', '.svg', '.dot',
)

# FORBIDDEN_PATTERNS_BEGIN
FORBIDDEN = [
    ('local path', re.compile(r'(?:/Users/|/home/|(?i:C:[\\/]Users[\\/]))')),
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

# Private terms never live in this repository. One Python regex per line, "#" for comments:
# from the PRIVACY_DENYLIST variable (a CI secret), else the file named by
# PRIVACY_DENYLIST_FILE, else the untracked .privacy-denylist at the repository root.
DENYLIST_FILE = '.privacy-denylist'


def load_denylist() -> list[tuple[str, re.Pattern]]:
    text = os.environ.get('PRIVACY_DENYLIST', '')
    if not text.strip():
        named = os.environ.get('PRIVACY_DENYLIST_FILE')
        path = Path(named) if named else ROOT / DENYLIST_FILE
        if named or path.exists():
            text = path.read_text(encoding='utf-8')
    loaded = []
    for number, line in enumerate(text.splitlines(), 1):
        line = line.strip()
        if not line or line.startswith('#'):
            continue
        try:
            loaded.append(('private term', re.compile(line)))
        except re.error:
            raise SystemExit(f'privacy denylist line {number}: invalid regex') from None
    return loaded


def patterns() -> list[tuple[str, re.Pattern]]:
    return FORBIDDEN + load_denylist()

PDF_OBJ_RE = re.compile(rb'(\d+)\s+\d+\s+obj\b(.*?)endobj', re.S)
PDF_STREAM_RE = re.compile(rb'stream\r?\n(.*?)\r?\n?endstream', re.S)
PDF_TJ_ARRAY_RE = re.compile(r'\[(.*?)\]\s*TJ', re.S)
PDF_LITERAL_STR_RE = re.compile(r'\(((?:\\.|[^\\()])*)\)')
PDF_HEX_UTF16_RE = re.compile(rb'<(feff(?:[0-9a-fA-F]{4})+)>', re.I)
PDF_FONT_REF_RE = re.compile(rb'/([A-Za-z0-9_+-]+)\s+(\d+)\s+\d+\s+R')
PDF_TOUNICODE_RE = re.compile(rb'/ToUnicode\s+(\d+)\s+\d+\s+R')
PDF_BFCHAR_BLOCK_RE = re.compile(r'beginbfchar\s+(.*?)\s+endbfchar', re.S)
PDF_BFRANGE_BLOCK_RE = re.compile(r'beginbfrange\s+(.*?)\s+endbfrange', re.S)
PDF_BFCHAR_ENTRY_RE = re.compile(r'<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>')
PDF_BFRANGE_ENTRY_RE = re.compile(
    r'<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>\s*(?:<([0-9A-Fa-f]+)>|\[(.*?)\])',
    re.S,
)
PDF_TEXT_OP_RE = re.compile(
    r'/([A-Za-z0-9_+-]+)\s+[-+]?\d*\.?\d+\s+Tf'
    r'|\[(.*?)\]\s*TJ'
    r'|<([0-9A-Fa-f\s]+)>\s*Tj'
    r'|\(((?:\\.|[^\\()])*)\)\s*Tj'
    r'|\b(T\*|ET)\b',
    re.S,
)
PDF_STREAM_BODY_RE = re.compile(rb'stream\r?\n.*?endstream', re.S)
PDF_HEX_STRING_RE = re.compile(r'(?<!<)<([0-9A-Fa-f\s]{8,})>')
PDF_FILTER_RE = re.compile(r'/Filter\s*(\[[^\]]*\]|/[A-Za-z0-9]+)')
PDF_TJ_ITEM_RE = re.compile(r'<([0-9A-Fa-f\s]+)>|\(((?:\\.|[^\\()])*)\)|([-+]?\d*\.?\d+)')


class PdfStreamOversizeError(ValueError):
    """Raised when compressed PDF streams exceed per-stream or aggregate byte budgets."""


def _unescape_pdf_literal(text: str) -> str:
    return re.sub(
        r'\\([0-7]{1,3}|[\\()])',
        lambda m: chr(int(m.group(1), 8) & 0xFF) if m.group(1)[0] in '01234567' else m.group(1),
        text,
    )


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
        visible = ZERO_WIDTH_RE.sub('', html.unescape(line))
        for label, pattern in patterns():
            # Never echo the match: CI logs for a public repository are public.
            if pattern.search(line) or pattern.search(visible):
                hits.append(f'{rel}:{line_no}: forbidden {label}')
    return hits


def _decompress_stream(raw: bytes, max_bytes: int = MAX_STREAM_BYTES) -> bytes | None:
    for candidate, wbits in (
        (raw, zlib.MAX_WBITS),
        (raw.rstrip(b'\r\n'), zlib.MAX_WBITS),
        (raw, -zlib.MAX_WBITS),
    ):
        try:
            decomp = zlib.decompressobj(wbits)
            out = decomp.decompress(candidate, max_bytes + 1)
            if len(out) > max_bytes or decomp.unconsumed_tail:
                raise PdfStreamOversizeError(f'decompressed PDF stream exceeds {max_bytes} bytes')
            tail = decomp.flush(max_bytes + 1 - len(out))
            out += tail
            if len(out) > max_bytes:
                raise PdfStreamOversizeError(f'decompressed PDF stream exceeds {max_bytes} bytes')
            return out
        except PdfStreamOversizeError:
            raise
        except zlib.error:
            continue
    return None


def _decode_utf16_hex(hex_str: str) -> str:
    clean = re.sub(r'\s+', '', hex_str)
    if len(clean) % 2 == 1:
        clean = '0' + clean
    raw = bytes.fromhex(clean)
    if len(raw) == 1:
        return chr(raw[0])
    if len(raw) % 2 == 1:
        raw = b'\x00' + raw
    return raw.decode('utf-16-be', errors='replace')


def _parse_tounicode_cmap(text: str) -> tuple[dict[tuple[int, int], str], set[int]]:
    """Parse PDF /ToUnicode CMap bfchar/bfrange tables into {(byte_len, code): unicode}."""
    mapping: dict[tuple[int, int], str] = {}
    widths: set[int] = set()
    for block in PDF_BFCHAR_BLOCK_RE.findall(text):
        for src_hex, dst_hex in PDF_BFCHAR_ENTRY_RE.findall(block):
            width = max(1, (len(src_hex) + 1) // 2)
            widths.add(width)
            mapping[(width, int(src_hex, 16))] = _decode_utf16_hex(dst_hex)
    for block in PDF_BFRANGE_BLOCK_RE.findall(text):
        for start_hex, end_hex, dst_hex, arr_body in PDF_BFRANGE_ENTRY_RE.findall(block):
            width = max(1, (len(start_hex) + 1) // 2)
            widths.add(width)
            start = int(start_hex, 16)
            end = int(end_hex, 16)
            if end < start or (end - start) > MAX_BFRANGE_SPAN:
                continue
            if dst_hex:
                base_val = int(dst_hex, 16)
                dst_bytes = max(2, (len(dst_hex) + 1) // 2)
                if dst_bytes % 2 == 1:
                    dst_bytes += 1
                for offset in range(end - start + 1):
                    val = base_val + offset
                    try:
                        decoded = val.to_bytes(dst_bytes, 'big').decode('utf-16-be', errors='replace')
                    except OverflowError:
                        break
                    mapping[(width, start + offset)] = decoded
            elif arr_body:
                entries = re.findall(r'<([0-9A-Fa-f]+)>', arr_body)
                for offset, entry_hex in enumerate(entries):
                    if start + offset > end:
                        break
                    mapping[(width, start + offset)] = _decode_utf16_hex(entry_hex)
    return mapping, widths


def _decode_hex_cid_string(
    hex_str: str,
    cmap: dict[tuple[int, int], str],
    widths: list[int],
) -> str:
    clean = re.sub(r'\s+', '', hex_str)
    if len(clean) % 2 == 1:
        clean += '0'
    raw = bytes.fromhex(clean)
    if not cmap:
        if raw.startswith(b'\xfe\xff'):
            return raw[2:].decode('utf-16-be', errors='replace')
        return raw.decode('latin-1', errors='replace')
    out: list[str] = []
    pos = 0
    n = len(raw)
    ordered_widths = widths or [2, 1]
    while pos < n:
        matched = False
        for w in ordered_widths:
            if pos + w <= n:
                code = int.from_bytes(raw[pos:pos + w], 'big')
                ch = cmap.get((w, code))
                if ch is not None:
                    out.append(ch)
                    pos += w
                    matched = True
                    break
        if not matched:
            step = ordered_widths[0] if pos + ordered_widths[0] <= n else 1
            pos += step
    return ''.join(out)


def _extract_pdf_tj_text(stream_text: str) -> list[str]:
    extracted: list[str] = []
    for array_match in PDF_TJ_ARRAY_RE.finditer(stream_text):
        parts = [_unescape_pdf_literal(m.group(1)) for m in PDF_LITERAL_STR_RE.finditer(array_match.group(1))]
        if parts:
            extracted.append(''.join(parts))
    return extracted


def _extract_pdf_streams(
    data: bytes,
    max_stream_bytes: int = MAX_STREAM_BYTES,
    max_total_bytes: int = MAX_TOTAL_DECOMPRESSED_BYTES,
) -> list[tuple[int, int, bytes]]:
    """Decompress each PDF stream at most once, enforcing per-stream and aggregate budgets."""
    streams: list[tuple[int, int, bytes]] = []
    total_decompressed = 0
    for match in PDF_STREAM_RE.finditer(data):
        raw_stream = match.group(1)
        remaining = max_total_bytes - total_decompressed
        limit = min(max_stream_bytes, remaining)
        try:
            dec = _decompress_stream(raw_stream, max_bytes=limit)
        except PdfStreamOversizeError as exc:
            if remaining < max_stream_bytes:
                raise PdfStreamOversizeError(
                    f'aggregate decompressed PDF streams exceed {max_total_bytes} bytes'
                ) from exc
            raise
        if dec is not None:
            total_decompressed += len(dec)
            if total_decompressed > max_total_bytes:
                raise PdfStreamOversizeError(
                    f'aggregate decompressed PDF streams exceed {max_total_bytes} bytes'
                )
            payload = dec
        else:
            payload = raw_stream
        streams.append((match.start(1), match.end(1), payload))
    return streams


def _extract_pdf_text_from_streams(
    data: bytes,
    streams: list[tuple[int, int, bytes]],
) -> list[tuple[str, str]]:
    """Extract decoded text chunks using pre-decompressed PDF streams and /ToUnicode CMaps."""
    objs: dict[int, tuple[int, int, bytes]] = {}
    for m in PDF_OBJ_RE.finditer(data):
        objs[int(m.group(1))] = (m.start(2), m.end(2), m.group(2))

    # 1. Parse any /ToUnicode CMaps from already-decompressed streams inside numbered objects.
    cmaps_by_obj: dict[int, tuple[dict[tuple[int, int], str], list[int]]] = {}
    merged_cmap: dict[tuple[int, int], str] = {}
    merged_widths: set[int] = set()

    for obj_num, (obj_start, obj_end, _) in objs.items():
        payload = next(
            (s_payload for s_start, s_end, s_payload in streams if obj_start <= s_start and s_end <= obj_end),
            None,
        )
        if payload is None:
            continue
        if b'begincmap' in payload and (b'beginbfchar' in payload or b'beginbfrange' in payload):
            mapping, widths = _parse_tounicode_cmap(payload.decode('latin-1', errors='replace'))
            if mapping:
                cmaps_by_obj[obj_num] = (mapping, sorted(widths, reverse=True))
                merged_cmap.update(mapping)
                merged_widths.update(widths)

    # 2. Map PDF font objects -> /ToUnicode CMap, then font resource names (/F4) -> CMap.
    font_obj_to_cmap: dict[int, tuple[dict[tuple[int, int], str], list[int]]] = {}
    for obj_num, (_, _, body) in objs.items():
        tm = PDF_TOUNICODE_RE.search(body)
        if tm:
            cmap_obj = int(tm.group(1))
            if cmap_obj in cmaps_by_obj:
                font_obj_to_cmap[obj_num] = cmaps_by_obj[cmap_obj]

    font_name_to_cmap: dict[str, tuple[dict[tuple[int, int], str], list[int]]] = {}
    for _, _, body in objs.values():
        if b'/Font' not in body:
            continue
        for fname_b, ref_b in PDF_FONT_REF_RE.findall(body):
            ref_num = int(ref_b)
            if ref_num in font_obj_to_cmap:
                font_name_to_cmap[fname_b.decode('latin-1', errors='replace')] = font_obj_to_cmap[ref_num]

    fallback_cmap = (merged_cmap, sorted(merged_widths, reverse=True)) if merged_cmap else ({}, [2, 1])

    # 3. Decode content streams (reusing already-decompressed payloads).
    decoded_chunks: list[tuple[str, str]] = []
    for idx, (_, _, payload) in enumerate(streams, 1):
        stream_text = payload.decode('latin-1', errors='replace')
        if 'begincmap' in stream_text:
            continue
        if 'Tj' not in stream_text and 'TJ' not in stream_text:
            continue
        active_cmap, active_widths = fallback_cmap
        pieces: list[str] = []
        for op in PDF_TEXT_OP_RE.finditer(stream_text):
            fname, tj_arr, hex_tj, lit_tj, brk = op.groups()
            if fname is not None:
                active_cmap, active_widths = font_name_to_cmap.get(fname, fallback_cmap)
            elif hex_tj is not None:
                pieces.append(_decode_hex_cid_string(hex_tj, active_cmap, active_widths))
            elif lit_tj is not None:
                pieces.append(_unescape_pdf_literal(lit_tj))
            elif tj_arr is not None:
                for item in PDF_TJ_ITEM_RE.finditer(tj_arr):
                    i_hex, i_lit, i_num = item.groups()
                    if i_hex is not None:
                        pieces.append(_decode_hex_cid_string(i_hex, active_cmap, active_widths))
                    elif i_lit is not None:
                        pieces.append(_unescape_pdf_literal(i_lit))
                    elif i_num is not None:
                        try:
                            if float(i_num) < -180.0:
                                pieces.append(' ')
                        except ValueError:
                            pass
            elif brk is not None:
                pieces.append('\n')
        text_out = ''.join(pieces).strip()
        if text_out:
            decoded_chunks.append((f'stream#{idx}:decoded', text_out))
    return decoded_chunks


def extract_pdf_text(
    data: bytes,
    max_stream_bytes: int = MAX_STREAM_BYTES,
    max_total_bytes: int = MAX_TOTAL_DECOMPRESSED_BYTES,
) -> list[tuple[str, str]]:
    """Extract decoded text chunks from PDF content streams using /ToUnicode CMaps and literals."""
    streams = _extract_pdf_streams(
        data,
        max_stream_bytes=max_stream_bytes,
        max_total_bytes=max_total_bytes,
    )
    return _extract_pdf_text_from_streams(data, streams)


def scan_pdf_bytes(
    rel: str,
    data: bytes,
    max_stream_bytes: int = MAX_STREAM_BYTES,
    max_total_bytes: int = MAX_TOTAL_DECOMPRESSED_BYTES,
) -> list[str]:
    hits: list[str] = []
    seen: set[tuple[str, str]] = set()

    def _scan_chunk(source: str, text: str) -> None:
        for label, pattern in patterns():
            match = pattern.search(text)
            if match:
                key = (label, match.group(0))
                if key not in seen:
                    seen.add(key)
                    hits.append(f'{rel} ({source}): forbidden {label}')

    raw = data.decode('latin-1', errors='replace')
    _scan_chunk('raw/metadata', raw)
    # Fail closed on anything this parser cannot read.
    dictionaries = PDF_STREAM_BODY_RE.sub(b'', data).decode('latin-1', errors='replace')
    if '/Encrypt' in dictionaries:
        hits.append(f'{rel}: encrypted PDF cannot be scanned')
    for value in PDF_FILTER_RE.findall(dictionaries):
        if set(re.findall(r'/([A-Za-z0-9]+)', value)) - {'FlateDecode'}:
            hits.append(f'{rel}: PDF stream filter cannot be scanned')
            break
    _scan_chunk('strings', _unescape_pdf_literal(dictionaries))
    for hex_text in PDF_HEX_STRING_RE.findall(dictionaries):
        digits = re.sub(r'\s+', '', hex_text)
        _scan_chunk('hex-string', bytes.fromhex(digits + '0' * (len(digits) % 2)).decode('latin-1'))
    for hex_match in PDF_HEX_UTF16_RE.finditer(data):
        try:
            decoded = bytes.fromhex(hex_match.group(1).decode('ascii')).decode('utf-16-be', errors='replace')
            _scan_chunk('utf16-metadata', decoded)
        except ValueError:
            pass
    try:
        streams = _extract_pdf_streams(
            data,
            max_stream_bytes=max_stream_bytes,
            max_total_bytes=max_total_bytes,
        )
        for idx, (_, _, payload) in enumerate(streams, 1):
            stream_text = payload.decode('latin-1', errors='replace')
            _scan_chunk(f'stream#{idx}', stream_text)
            utf8_text = payload.decode('utf-8', errors='replace')
            if utf8_text != stream_text:
                _scan_chunk(f'stream#{idx}', utf8_text)
            tj_lines = _extract_pdf_tj_text(stream_text)
            if tj_lines:
                _scan_chunk(f'stream#{idx}:TJ', '\n'.join(tj_lines))
        for source, decoded_text in _extract_pdf_text_from_streams(data, streams):
            _scan_chunk(source, decoded_text)
    except PdfStreamOversizeError as exc:
        hits.append(f'{rel}: rejected oversize compressed PDF stream ({exc})')
    return hits


def _read_bounded_regular_bytes(path: Path, rel: str, max_bytes: int) -> tuple[bytes | None, str | None]:
    if path.is_symlink():
        return None, f'{rel}: tracked symlink not permitted'
    flags = os.O_RDONLY | getattr(os, 'O_NOFOLLOW', 0) | getattr(os, 'O_NONBLOCK', 0)
    try:
        fd = os.open(path, flags)
    except OSError as exc:
        if exc.errno == errno.ELOOP:
            return None, f'{rel}: tracked symlink not permitted'
        if exc.errno == errno.ENOENT:
            return None, None
        return None, f'{rel}: failed to open regular file ({exc})'
    try:
        st = os.fstat(fd)
        if stat.S_ISDIR(st.st_mode):
            return None, None
        if not stat.S_ISREG(st.st_mode):
            return None, f'{rel}: non-regular file not permitted'
        if st.st_size > max_bytes:
            return None, f'{rel}: file exceeds maximum scan size ({max_bytes} bytes)'
        with os.fdopen(fd, 'rb') as f:
            fd = -1
            data = f.read(max_bytes + 1)
    finally:
        if fd != -1:
            os.close(fd)
    if len(data) > max_bytes:
        return None, f'{rel}: file exceeds maximum scan size ({max_bytes} bytes)'
    return data, None


def scan_repo(root: Path = ROOT, max_file_bytes: int = MAX_FILE_BYTES) -> tuple[int, list[str]]:
    raw = subprocess.check_output(['git', '-C', str(root), 'ls-files', '-z']).decode().strip('\0')
    tracked = [rel for rel in raw.split('\0') if rel]
    hits: list[str] = []
    scanned = 0
    for index, rel in enumerate(sorted(tracked), 1):
        path = root / rel
        shown = rel
        for label, pattern in patterns():
            if pattern.search(rel):
                shown = f'<tracked file #{index}>'
                hits.append(f'{shown}: forbidden {label} in file name')
        data, err = _read_bounded_regular_bytes(path, rel, max_file_bytes)
        if err is not None:
            hits.append(err.replace(rel, shown))
            continue
        if data is None:
            continue
        if rel.lower().endswith('.pdf'):
            scanned += 1
            hits.extend(h.replace(rel, shown, 1) for h in scan_pdf_bytes(rel, data))
            continue
        if data.startswith(UTF16_BOMS):
            text = data.decode('utf-16', errors='replace')
        elif _is_text_file(rel, data) and b'\x00' not in data:
            text = data.decode('utf-8', errors='replace')
        else:
            hits.append(f'{shown}: binary file cannot be scanned')
            continue
        scanned += 1
        hits.extend(h.replace(rel, shown, 1) for h in scan_text(rel, text))
    return scanned, hits


def main() -> int:
    terms = len(load_denylist())
    if not terms:
        warning = (
            'NO PRIVATE DENYLIST LOADED: private terms were NOT checked, only generic '
            f'paths, keys and tokens. Set PRIVACY_DENYLIST or create {DENYLIST_FILE}.'
        )
        if os.environ.get('PRIVACY_REQUIRE_DENYLIST'):
            raise SystemExit(warning)
        print(f'WARNING: {warning}', file=sys.stderr)
    scanned, hits = scan_repo(ROOT)
    if hits:
        raise SystemExit('\n'.join(hits))
    print(f'Privacy scan clean across {scanned} tracked files ({terms} private patterns loaded)')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
