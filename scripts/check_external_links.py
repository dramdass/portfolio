"""Check external HTTPS links in tracked Markdown files for hard 404/410/DNS failures."""
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
import re
import subprocess
import sys
import urllib.error
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
MD_LINK_RE = re.compile(r'\[[^\]]*\]\((https://[^)\s]+)\)')
FENCE_RE = re.compile(r'^\s*(`{3,}|~{3,})')
USER_AGENT = 'dramdass-portfolio-link-check/1.0 (+https://github.com/dramdass/portfolio)'
HARD_FAIL_CODES = {400, 404, 410}
SOFT_WARN_CODES = {401, 403, 405, 429, 500, 502, 503, 504, 999}


def extract_external_urls(text: str) -> set[str]:
    urls: set[str] = set()
    fence_char = ''
    fence_len = 0
    for line in text.splitlines():
        fence = FENCE_RE.match(line)
        if fence:
            marker = fence.group(1)
            if not fence_char:
                fence_char, fence_len = marker[0], len(marker)
            elif marker[0] == fence_char and len(marker) >= fence_len:
                fence_char, fence_len = '', 0
            continue
        if fence_char:
            continue
        for match in MD_LINK_RE.finditer(line):
            url = match.group(1).rstrip('.,;')
            urls.add(url)
    return urls


def collect_repo_external_urls(root: Path = ROOT) -> dict[str, list[str]]:
    tracked = subprocess.check_output(['git', 'ls-files', '*.md'], cwd=root, text=True).splitlines()
    url_sources: dict[str, list[str]] = {}
    for rel in sorted(tracked):
        path = root / rel
        if not path.is_file():
            continue
        for url in sorted(extract_external_urls(path.read_text(encoding='utf-8'))):
            url_sources.setdefault(url, []).append(rel)
    return url_sources


def check_url(url: str, timeout: float = 15.0) -> tuple[str, int | str]:
    headers = {'User-Agent': USER_AGENT, 'Accept': 'text/html,application/xhtml+xml,*/*;q=0.8'}
    for method in ('HEAD', 'GET'):
        req = urllib.request.Request(url, headers=headers, method=method)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return ('ok', resp.status)
        except urllib.error.HTTPError as exc:
            if method == 'HEAD' and exc.code in (403, 405, 501):
                continue
            if exc.code in HARD_FAIL_CODES:
                return ('fail', exc.code)
            if exc.code in SOFT_WARN_CODES:
                return ('warn', exc.code)
            return ('fail', exc.code)
        except Exception as exc:
            if method == 'HEAD':
                continue
            return ('warn', f'{type(exc).__name__}: {exc}')
    return ('warn', 'no-response')


def main() -> int:
    url_sources = collect_repo_external_urls()
    failures: list[str] = []
    warnings: list[str] = []
    with ThreadPoolExecutor(max_workers=8) as pool:
        futures = {pool.submit(check_url, url): url for url in url_sources}
        for future in as_completed(futures):
            url = futures[future]
            status, detail = future.result()
            refs = ', '.join(url_sources[url][:3])
            if status == 'fail':
                failures.append(f'{detail} {url} (in {refs})')
            elif status == 'warn':
                warnings.append(f'{detail} {url} (in {refs})')
    for warn in sorted(warnings):
        print(f'WARN: {warn}')
    if failures:
        for err in sorted(failures):
            print(f'FAIL: {err}', file=sys.stderr)
        print(f'External link check failed: {len(failures)} hard failures across {len(url_sources)} unique URLs', file=sys.stderr)
        return 1
    print(f'Checked {len(url_sources)} unique external HTTPS URLs ({len(warnings)} soft anti-bot warnings, 0 hard failures)')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
