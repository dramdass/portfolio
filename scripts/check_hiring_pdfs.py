"""Verify hiring PDFs match their source Markdown (validity, page count, URI parity, and freshness)."""
import os
from pathlib import Path
import re
import subprocess
import sys

from check_privacy import extract_pdf_text

ROOT = Path(__file__).resolve().parents[1]

EXPECTED_DOCS = (
    ('Dennis-Ramdass-Resume', 2),
    ('Dennis-Ramdass-Cover-Letter', 1),
)

# Headings the PDF template leaves out.
OMITTED_HEADING_RE = re.compile(r'(?m)^#+\s*\**Profile\**\s*$')
MD_LINK_LABEL_RE = re.compile(r'\[([^\]]*)\]\([^)]*\)')
MD_URL_RE = re.compile(r'https?://[^\s\)\]>]+')
PDF_URI_LIT_RE = re.compile(rb'/URI\s*\(((?:\\.|[^\\()])+)\)')
PDF_URI_HEX_RE = re.compile(rb'/URI\s*<([0-9A-Fa-f\s]+)>')
PDF_PAGE_RE = re.compile(rb'/Type\s*/Page\b')


def _norm_url(url: str) -> str:
    return url.rstrip('.,;').rstrip('/')


def _letters(text: str) -> str:
    return ''.join(ch for ch in text.lower() if ch.isalnum())


def body_text_matches(markdown: str, pdf: bytes) -> bool:
    """Compare letters and digits only, so layout, wrapping and markup do not matter."""
    source = MD_LINK_LABEL_RE.sub(r'\1', OMITTED_HEADING_RE.sub('', markdown))
    return _letters(source) == _letters(' '.join(text for _, text in extract_pdf_text(pdf)))


def extract_markdown_urls(text: str) -> set[str]:
    return {_norm_url(m.group(0)) for m in MD_URL_RE.finditer(text)}


def extract_pdf_uris(data: bytes) -> set[str]:
    uris: set[str] = set()
    for match in PDF_URI_LIT_RE.finditer(data):
        raw = match.group(1).decode('latin-1', errors='replace')
        raw = re.sub(r'\\([\\()])', r'\1', raw)
        if raw.startswith(('http://', 'https://')):
            uris.add(_norm_url(raw))
    for match in PDF_URI_HEX_RE.finditer(data):
        clean = re.sub(rb'\s+', b'', match.group(1)).decode('ascii', errors='ignore')
        if len(clean) % 2 == 1:
            clean += '0'
        try:
            raw_bytes = bytes.fromhex(clean)
        except ValueError:
            continue
        raw = (
            raw_bytes[2:].decode('utf-16-be', errors='replace')
            if raw_bytes.startswith(b'\xfe\xff')
            else raw_bytes.decode('latin-1', errors='replace')
        )
        if raw.startswith(('http://', 'https://')):
            uris.add(_norm_url(raw))
    return uris


def _git_last_commit_ts(root: Path, rel: str) -> int | None:
    try:
        out = subprocess.check_output(
            ['git', 'log', '-n', '1', '--format=%ct', '--', rel],
            cwd=root,
            stderr=subprocess.DEVNULL,
            text=True,
        ).strip()
        return int(out) if out else None
    except Exception:
        return None


def _git_is_dirty(root: Path, rel: str) -> bool | None:
    try:
        out = subprocess.check_output(
            ['git', 'status', '--porcelain', '--', rel],
            cwd=root,
            stderr=subprocess.DEVNULL,
            text=True,
        )
        return bool(out.strip())
    except Exception:
        return None


def check_hiring_pdfs(root: Path = ROOT, require_git_history: bool | None = None) -> list[str]:
    if require_git_history is None:
        require_git_history = os.environ.get('CI', '').lower() == 'true'
    errors: list[str] = []
    for stem, expected_pages in EXPECTED_DOCS:
        md_rel = f'hiring/{stem}.md'
        pdf_rel = f'hiring/{stem}.pdf'
        md_path = root / md_rel
        pdf_path = root / pdf_rel
        if not md_path.is_file():
            errors.append(f'Missing source Markdown: {md_rel}')
            continue
        if not pdf_path.is_file():
            errors.append(f'Missing PDF: {pdf_rel}')
            continue
        data = pdf_path.read_bytes()
        if not data.startswith(b'%PDF-') or b'%%EOF' not in data[-2048:]:
            errors.append(f'{pdf_rel}: invalid PDF header or EOF marker')
            continue
        pages = len(PDF_PAGE_RE.findall(data))
        if pages != expected_pages:
            errors.append(f'{pdf_rel}: expected {expected_pages} page(s), found {pages}')
        md_urls = extract_markdown_urls(md_path.read_text(encoding='utf-8'))
        pdf_uris = extract_pdf_uris(data)
        missing = sorted(md_urls - pdf_uris)
        if missing:
            errors.append(f'{pdf_rel}: missing Markdown link(s) in PDF: {", ".join(missing)}')
        extra = sorted(pdf_uris - md_urls)
        if extra:
            errors.append(f'{pdf_rel}: stale extra URI(s) not in {md_rel}: {", ".join(extra)}')
        try:
            same_text = body_text_matches(md_path.read_text(encoding='utf-8'), data)
        except ValueError as exc:
            errors.append(f'{pdf_rel}: unable to read text ({exc})')
        else:
            if not same_text:
                errors.append(f'{pdf_rel}: body text differs from {md_rel} (regenerate PDF)')
        md_ts = _git_last_commit_ts(root, md_rel)
        pdf_ts = _git_last_commit_ts(root, pdf_rel)
        if require_git_history and (md_ts is None or pdf_ts is None):
            errors.append(f'{pdf_rel}: unable to verify git commit freshness (shallow clone or untracked file)')
        elif md_ts is not None and pdf_ts is not None and pdf_ts < md_ts:
            errors.append(f'{pdf_rel}: older than last commit to {md_rel} (regenerate PDF)')
        md_dirty = _git_is_dirty(root, md_rel)
        pdf_dirty = _git_is_dirty(root, pdf_rel)
        if md_dirty is True and pdf_dirty is False:
            errors.append(f'{pdf_rel}: {md_rel} has uncommitted edits but {pdf_rel} was not regenerated')
    return errors


def main() -> int:
    errors = check_hiring_pdfs()
    if errors:
        for err in errors:
            print(f'ERROR: {err}', file=sys.stderr)
        return 1
    print(f'Verified {len(EXPECTED_DOCS)} hiring PDFs (validity, page count, symmetric URI parity, text parity, freshness)')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
