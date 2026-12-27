#!/usr/bin/env python3
"""Validate all portfolio SVG diagrams (XML, explicit dimensions, safety, and spec parity)."""
from __future__ import annotations

import errno
import math
import os
from pathlib import Path
import re
import stat
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
DIAGRAMS_DIR = ROOT / 'diagrams'
SPECS_DIR = DIAGRAMS_DIR / 'specs'
MAX_SVG_BYTES = 2 * 1024 * 1024

SVG_NS = 'http://www.w3.org/2000/svg'
FORBIDDEN_TAGS = frozenset({
    'script',
    'foreignobject',
    'iframe',
    'object',
    'embed',
    'style',
    'animate',
    'animatemotion',
    'animatetransform',
    'set',
    'handler',
    'listener',
    'meta',
    'link',
    'base',
    'audio',
    'video',
    'source',
    'track',
    'discard',
})
URL_ATTRS = frozenset({'href', 'src', 'action', 'formaction', 'data'})
UNSAFE_SCHEME_RE = re.compile(r'^(?:javascript|vbscript|data|file|https?):|^//', re.IGNORECASE)
CSS_URL_RE = re.compile(r'url\(\s*["\']?([^"\')]+)["\']?\s*\)', re.IGNORECASE)
CSS_IMPORT_RE = re.compile(r'@import\b', re.IGNORECASE)
CSS_FUNC_RE = re.compile(r'\b(?:image-set|cross-fade)\s*\(', re.IGNORECASE)
FORBIDDEN_XML_DECL_RE = re.compile(r'<!(?:DOCTYPE|ENTITY)', re.IGNORECASE)
FORBIDDEN_PI_RE = re.compile(r'<\?(?!xml(?:\s|$))')


def _namespace(tag: str) -> str:
    if tag.startswith('{') and '}' in tag:
        return tag[1:].split('}', 1)[0]
    return ''


def _local_name(tag: str) -> str:
    if '}' in tag:
        return tag.rsplit('}', 1)[1].lower()
    return tag.lower()


def _normalize_uri(value: str) -> str:
    return re.sub(r'[\x00-\x20]+', '', value)


def _check_element_safety(svg_name: str, root: ET.Element) -> list[str]:
    errors: list[str] = []
    for elem in root.iter():
        ns = _namespace(elem.tag)
        if ns not in (SVG_NS, ''):
            errors.append(f'{svg_name}: disallowed XML namespace {ns!r} on <{_local_name(elem.tag)}>')
        lname = _local_name(elem.tag)
        if lname in FORBIDDEN_TAGS:
            errors.append(f'{svg_name}: disallowed <{lname}> element')
        for attr_key, attr_val in elem.attrib.items():
            aname = _local_name(attr_key)
            if aname.startswith('on'):
                errors.append(f'{svg_name}: disallowed event handler attribute {aname}')
                continue
            if aname == 'style':
                errors.append(f'{svg_name}: disallowed inline style attribute')
                continue
            cleaned = _normalize_uri(attr_val)
            if aname in URL_ATTRS:
                if cleaned and not cleaned.startswith('#') and UNSAFE_SCHEME_RE.match(cleaned):
                    errors.append(f'{svg_name}: disallowed external or active URL in {aname}')
                elif cleaned and not cleaned.startswith('#'):
                    errors.append(f'{svg_name}: external reference in {aname} is not permitted')
                continue
            if CSS_IMPORT_RE.search(attr_val):
                errors.append(f'{svg_name}: disallowed CSS @import in {aname}')
            if CSS_FUNC_RE.search(attr_val):
                errors.append(f'{svg_name}: disallowed CSS image function in {aname}')
            for url_target in CSS_URL_RE.findall(attr_val):
                target_clean = _normalize_uri(url_target)
                if not target_clean.startswith('#'):
                    errors.append(f'{svg_name}: disallowed external url() reference in {aname}')
    return errors


def _read_bounded_svg(svg_path: Path, max_bytes: int = MAX_SVG_BYTES) -> tuple[str | None, str | None]:
    if svg_path.is_symlink():
        return None, f'{svg_path.name}: symlink not permitted'
    flags = os.O_RDONLY | getattr(os, 'O_NOFOLLOW', 0) | getattr(os, 'O_NONBLOCK', 0)
    try:
        fd = os.open(svg_path, flags)
    except OSError as exc:
        if exc.errno == errno.ELOOP:
            return None, f'{svg_path.name}: symlink not permitted'
        return None, f'{svg_path.name}: failed to read file ({exc})'
    try:
        st = os.fstat(fd)
        if not stat.S_ISREG(st.st_mode):
            return None, f'{svg_path.name}: not a regular file'
        if st.st_size > max_bytes:
            return None, f'{svg_path.name}: file exceeds {max_bytes} byte limit'
        with os.fdopen(fd, 'rb') as f:
            fd = -1
            raw = f.read(max_bytes + 1)
    finally:
        if fd != -1:
            os.close(fd)
    if len(raw) > max_bytes:
        return None, f'{svg_path.name}: file exceeds {max_bytes} byte limit'
    try:
        return raw.decode('utf-8'), None
    except UnicodeDecodeError as exc:
        return None, f'{svg_path.name}: invalid UTF-8 ({exc})'


def validate_svg_file(svg_path: Path, max_bytes: int = MAX_SVG_BYTES) -> list[str]:
    errors: list[str] = []
    text, read_err = _read_bounded_svg(svg_path, max_bytes=max_bytes)
    if read_err is not None or text is None:
        return [read_err or f'{svg_path.name}: unreadable SVG']
    if FORBIDDEN_XML_DECL_RE.search(text):
        return [f'{svg_path.name}: disallowed XML DOCTYPE/ENTITY declaration']
    if FORBIDDEN_PI_RE.search(text):
        return [f'{svg_path.name}: disallowed XML processing instruction']
    try:
        root = ET.fromstring(text)
    except ET.ParseError as exc:
        return [f'{svg_path.name}: invalid XML ({exc})']

    if root.tag not in (f'{{{SVG_NS}}}svg', 'svg'):
        errors.append(f'{svg_path.name}: root element must be <svg>')

    errors.extend(_check_element_safety(svg_path.name, root))

    dims: dict[str, float] = {}
    for attr in ('width', 'height'):
        val = root.attrib.get(attr, '').strip()
        if not val:
            errors.append(f'{svg_path.name}: missing explicit {attr} attribute')
            continue
        try:
            num = float(val)
        except ValueError:
            errors.append(f'{svg_path.name}: non-numeric {attr}')
            continue
        if not math.isfinite(num) or num <= 0:
            errors.append(f'{svg_path.name}: {attr} must be a finite positive number')
        else:
            dims[attr] = num

    vb = root.attrib.get('viewBox', '').strip()
    if not vb:
        errors.append(f'{svg_path.name}: missing explicit viewBox attribute')
    else:
        parts = re.split(r'[\s,]+', vb)
        if len(parts) != 4:
            errors.append(f'{svg_path.name}: viewBox must have four numbers')
        else:
            try:
                nums = [float(p) for p in parts]
            except ValueError:
                errors.append(f'{svg_path.name}: viewBox contains non-numeric value')
            else:
                if not all(math.isfinite(n) for n in nums) or nums[2] <= 0 or nums[3] <= 0:
                    errors.append(f'{svg_path.name}: viewBox dimensions must be finite positive numbers')
                elif 'width' in dims and 'height' in dims:
                    if abs(nums[2] - dims['width']) > 1e-3 or abs(nums[3] - dims['height']) > 1e-3:
                        errors.append(f'{svg_path.name}: viewBox size does not match width/height')

    if root.attrib.get('role') != 'img':
        errors.append(f'{svg_path.name}: missing role="img"')
    has_title = any(
        el.tag in (f'{{{SVG_NS}}}title', 'title') and (el.text or '').strip()
        for el in root
    )
    if not has_title:
        errors.append(f'{svg_path.name}: missing accessible <title>')
    return errors


def main() -> int:
    sys.path.insert(0, str(ROOT / 'scripts'))
    import render_diagrams

    svgs = sorted(DIAGRAMS_DIR.glob('*.svg'))
    specs = sorted(SPECS_DIR.glob('*.json'))
    errors: list[str] = []

    if not svgs or not specs:
        print('ERROR: missing diagrams or specs', file=sys.stderr)
        return 1

    for sp in specs:
        if sp.is_symlink():
            errors.append(f'{sp.name}: spec symlink not permitted')

    svg_stems = {p.stem for p in svgs}
    spec_stems = {p.stem for p in specs}
    for extra in sorted(svg_stems - spec_stems):
        errors.append(f'{extra}.svg has no matching spec in diagrams/specs/')
    for missing in sorted(spec_stems - svg_stems):
        errors.append(f'{missing}.json has no rendered diagrams/{missing}.svg')

    for p in svgs:
        errors.extend(validate_svg_file(p))

    if render_diagrams.main(['--check']) != 0:
        errors.append('rendered SVGs do not match diagrams/specs/*.json (run python3 scripts/render_diagrams.py)')

    if errors:
        for e in errors:
            print(f'ERROR: {e}', file=sys.stderr)
        return 1
    print(f'Verified {len(svgs)} editorial SVG diagrams (XML, explicit dimensions, safety, and spec parity)')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
