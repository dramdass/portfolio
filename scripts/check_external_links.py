"""Check external HTTPS links in tracked Markdown and HTML files with strict SSRF and TLS checks."""
from concurrent.futures import ThreadPoolExecutor, as_completed
import ipaddress
from pathlib import Path
import re
import socket
import ssl
import subprocess
import sys
import urllib.error
from urllib.parse import urljoin, urlsplit
import urllib.request

from check_links import HTML_LINK_RE, MD_AUTOLINK_RE, MD_LINK_RE, MD_REF_DEF_RE, iter_markdown_lines

ROOT = Path(__file__).resolve().parents[1]
USER_AGENT = 'dramdass-portfolio-link-check/1.0 (+https://github.com/dramdass/portfolio)'
HARD_FAIL_CODES = {400, 404, 410}
SOFT_WARN_CODES = {401, 403, 405, 429, 500, 502, 503, 504, 999}
MAX_REDIRECTS = 5


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


_OPENER = urllib.request.build_opener(_NoRedirect())


def extract_external_urls(text: str, is_markdown: bool = True) -> set[str]:
    urls: set[str] = set()
    lines = iter_markdown_lines(text) if is_markdown else enumerate(text.splitlines(), 1)
    for _, line in lines:
        candidates: list[str] = []
        if is_markdown:
            for m in MD_LINK_RE.finditer(line):
                candidates.append(m.group(1) or m.group(2))
            rm = MD_REF_DEF_RE.match(line)
            if rm:
                candidates.append(rm.group(1) or rm.group(2))
            for m in MD_AUTOLINK_RE.finditer(line):
                candidates.append(m.group(1))
        for m in HTML_LINK_RE.finditer(line):
            candidates.append(m.group(1) or m.group(2) or m.group(3))
        for raw in candidates:
            cleaned = raw.strip().rstrip('.,;')
            if cleaned.startswith('https://'):
                urls.add(cleaned)
    return urls


def collect_repo_external_urls(root: Path = ROOT) -> dict[str, list[str]]:
    raw = subprocess.check_output(['git', '-C', str(root), 'ls-files', '-z', '--', '*.md', '*.html']).decode().strip('\0')
    tracked = [rel for rel in raw.split('\0') if rel]
    url_sources: dict[str, list[str]] = {}
    for rel in sorted(tracked):
        path = root / rel
        if path.is_symlink() or not path.is_file():
            continue
        is_md = rel.endswith('.md')
        for url in sorted(extract_external_urls(path.read_text(encoding='utf-8'), is_markdown=is_md)):
            url_sources.setdefault(url, []).append(rel)
    return url_sources


def validate_public_https_url(url: str) -> tuple[bool, str]:
    parsed = urlsplit(url)
    if parsed.scheme != 'https':
        return (False, f'unsafe scheme {parsed.scheme!r}')
    host = parsed.hostname
    if not host:
        return (False, 'missing hostname')
    port = parsed.port or 443
    try:
        infos = socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)
    except OSError as exc:
        return (False, f'dns-error: {exc}')
    if not infos:
        return (False, 'dns-error: no addresses')
    for info in infos:
        ip_text = info[4][0].split('%', 1)[0]
        ip = ipaddress.ip_address(ip_text)
        if not ip.is_global:
            return (False, f'non-public IP {ip_text} for {host}')
    return (True, '')


def check_url(url: str, timeout: float = 15.0) -> tuple[str, int | str]:
    headers = {'User-Agent': USER_AGENT, 'Accept': 'text/html,application/xhtml+xml,*/*;q=0.8'}
    for method in ('HEAD', 'GET'):
        current = url
        retry_with_get = False
        for _ in range(MAX_REDIRECTS + 1):
            ok, reason = validate_public_https_url(current)
            if not ok:
                if reason.startswith('dns-error:'):
                    return ('warn', reason)
                return ('fail', f'blocked target ({reason})')
            req = urllib.request.Request(current, headers=headers, method=method)
            try:
                with _OPENER.open(req, timeout=timeout) as resp:
                    return ('ok', resp.status)
            except urllib.error.HTTPError as exc:
                code = exc.code
                location = exc.headers.get('Location') if exc.headers else None
                exc.close()
                if code in (301, 302, 303, 307, 308) and location:
                    current = urljoin(current, location)
                    continue
                if method == 'HEAD' and code in (403, 405, 501):
                    retry_with_get = True
                    break
                if code in HARD_FAIL_CODES:
                    return ('fail', code)
                if code in SOFT_WARN_CODES:
                    return ('warn', code)
                return ('fail', code)
            except ssl.SSLError as exc:
                return ('fail', f'SSLError: {exc}')
            except urllib.error.URLError as exc:
                if isinstance(exc.reason, ssl.SSLError):
                    return ('fail', f'SSLError: {exc.reason}')
                if method == 'HEAD':
                    retry_with_get = True
                    break
                return ('warn', f'URLError: {exc.reason}')
            except Exception as exc:
                if method == 'HEAD':
                    retry_with_get = True
                    break
                return ('warn', f'{type(exc).__name__}: {exc}')
        if not retry_with_get:
            return ('fail', f'too many redirects (> {MAX_REDIRECTS})')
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
    print(f'Checked {len(url_sources)} unique external HTTPS URLs ({len(warnings)} soft warnings, 0 hard failures)')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
