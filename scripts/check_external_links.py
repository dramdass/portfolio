"""Check external HTTPS links in tracked Markdown and HTML files with strict SSRF and TLS checks."""
from concurrent.futures import ThreadPoolExecutor, as_completed
import http.client
import ipaddress
import json
from pathlib import Path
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

_NAT64_WELL_KNOWN = ipaddress.ip_network('64:ff9b::/96')
_NAT64_LOCAL = ipaddress.ip_network('64:ff9b:1::/48')


def _is_disallowed_ip(ip: ipaddress.IPv4Address | ipaddress.IPv6Address) -> bool:
    if isinstance(ip, ipaddress.IPv6Address):
        if ip.ipv4_mapped is not None and _is_disallowed_ip(ip.ipv4_mapped):
            return True
        if ip.sixtofour is not None and _is_disallowed_ip(ip.sixtofour):
            return True
        if ip.teredo is not None:
            server, client = ip.teredo
            if _is_disallowed_ip(server) or _is_disallowed_ip(client):
                return True
        if ip in _NAT64_WELL_KNOWN or ip in _NAT64_LOCAL:
            return True
    return (
        not ip.is_global
        or ip.is_private
        or ip.is_loopback
        or ip.is_link_local
        or ip.is_reserved
        or ip.is_multicast
        or ip.is_unspecified
    )


class SecurityError(Exception):
    """Raised when an outbound connection violates pinning or proxy-isolation invariants."""


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class _PinnedHTTPSConnection(http.client.HTTPSConnection):
    def __init__(
        self,
        host: str,
        port: int | None = None,
        *,
        pinned_host: str,
        pinned_port: int,
        pinned_addrs: list[tuple[int, int, int, str, tuple]],
        timeout: float = socket._GLOBAL_DEFAULT_TIMEOUT,
        source_address: tuple[str, int] | None = None,
        context: ssl.SSLContext | None = None,
    ) -> None:
        super().__init__(
            host,
            port=port,
            timeout=timeout,
            source_address=source_address,
            context=context,
        )
        self._pinned_host = pinned_host
        self._pinned_port = pinned_port
        self._pinned_addrs = pinned_addrs

    def connect(self) -> None:
        if self._tunnel_host:
            raise SecurityError('HTTPS proxy tunneling is disabled')
        req_host = self.host
        if req_host.startswith('[') and req_host.endswith(']'):
            req_host = req_host[1:-1]
        if req_host.lower() != self._pinned_host.lower() or self.port != self._pinned_port:
            raise SecurityError(
                f'pinned host mismatch: expected {self._pinned_host}:{self._pinned_port}, got {self.host}:{self.port}'
            )
        last_err: OSError | None = None
        sock: socket.socket | None = None
        for family, socktype, proto, _, sockaddr in self._pinned_addrs:
            candidate: socket.socket | None = None
            try:
                candidate = socket.socket(family, socktype, proto)
                if self.timeout is not socket._GLOBAL_DEFAULT_TIMEOUT:
                    candidate.settimeout(self.timeout)
                if self.source_address:
                    candidate.bind(self.source_address)
                candidate.connect(sockaddr)
                sock = candidate
                break
            except OSError as exc:
                last_err = exc
                if candidate is not None:
                    candidate.close()
        if sock is None:
            raise last_err if last_err is not None else OSError('failed to connect to validated address')
        try:
            self.sock = self._context.wrap_socket(sock, server_hostname=self._pinned_host)
        except BaseException:
            sock.close()
            raise


class _PinnedHTTPSHandler(urllib.request.HTTPSHandler):
    def __init__(
        self,
        pinned_host: str,
        pinned_port: int,
        pinned_addrs: list[tuple[int, int, int, str, tuple]],
        context: ssl.SSLContext,
    ) -> None:
        super().__init__(context=context)
        self._pinned_host = pinned_host
        self._pinned_port = pinned_port
        self._pinned_addrs = pinned_addrs

    def https_open(self, req: urllib.request.Request):
        def _factory(host: str, **kwargs):
            return _PinnedHTTPSConnection(
                host,
                pinned_host=self._pinned_host,
                pinned_port=self._pinned_port,
                pinned_addrs=self._pinned_addrs,
                **kwargs,
            )

        return self.do_open(_factory, req, context=self._context)


def _build_pinned_opener(
    host: str,
    port: int,
    addrs: list[tuple[int, int, int, str, tuple]],
) -> urllib.request.OpenerDirector:
    ctx = ssl.create_default_context()
    opener = urllib.request.OpenerDirector()
    for handler in (
        urllib.request.ProxyHandler({}),
        urllib.request.UnknownHandler(),
        _PinnedHTTPSHandler(host, port, addrs, context=ctx),
        urllib.request.HTTPDefaultErrorHandler(),
        _NoRedirect(),
        urllib.request.HTTPErrorProcessor(),
    ):
        opener.add_handler(handler)
    return opener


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
            if cleaned.lower().startswith(('https://', 'http://')):
                urls.add(cleaned)
    return urls


def collect_repo_external_urls(root: Path = ROOT) -> dict[str, list[str]]:
    raw = subprocess.check_output(['git', '-C', str(root), 'ls-files', '-z', '--', '*.md', '*.html', 'featured-work.json']).decode().strip('\0')
    tracked = [rel for rel in raw.split('\0') if rel]
    url_sources: dict[str, list[str]] = {}
    for rel in sorted(tracked):
        path = root / rel
        if path.is_symlink() or not path.is_file():
            continue
        if rel == 'featured-work.json':
            data = json.loads(path.read_text(encoding='utf-8'))
            if isinstance(data, dict):
                hrefs: list[str] = []
                for item in data.get('items') or []:
                    if isinstance(item, dict):
                        for link in item.get('links') or []:
                            if isinstance(link, dict) and isinstance(link.get('href'), str):
                                hrefs.append(link['href'])
                for lab in data.get('featured_labs') or []:
                    if isinstance(lab, dict) and isinstance(lab.get('href'), str):
                        hrefs.append(lab['href'])
                for raw_href in sorted(set(hrefs)):
                    cleaned = raw_href.strip()
                    if cleaned.lower().startswith(('https://', 'http://')):
                        url_sources.setdefault(cleaned, []).append(rel)
            continue
        is_md = rel.endswith('.md')
        for url in sorted(extract_external_urls(path.read_text(encoding='utf-8'), is_markdown=is_md)):
            url_sources.setdefault(url, []).append(rel)
    return url_sources


def resolve_public_https_target(
    url: str,
) -> tuple[bool, str, tuple[str, int, list[tuple[int, int, int, str, tuple]]] | None]:
    parsed = urlsplit(url)
    if parsed.scheme != 'https':
        return (False, f'unsafe scheme {parsed.scheme!r}', None)
    if parsed.username is not None or parsed.password is not None:
        return (False, 'credentials in URL not permitted', None)
    if '%' in parsed.netloc:
        return (False, 'percent-encoded or scoped host not permitted', None)
    host = parsed.hostname
    if not host:
        return (False, 'missing hostname', None)
    if '%' in host:
        return (False, 'percent-encoded or scoped host not permitted', None)
    try:
        raw_port = parsed.port
    except ValueError as exc:
        return (False, f'invalid port: {exc}', None)
    if raw_port is None:
        port = 443
    elif not (1 <= raw_port <= 65535):
        return (False, f'invalid port: {raw_port}', None)
    else:
        port = raw_port
    try:
        infos = socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)
    except OSError as exc:
        return (False, f'dns-error: {exc}', None)
    if not infos:
        return (False, 'dns-error: no addresses', None)
    validated: list[tuple[int, int, int, str, tuple]] = []
    for info in infos:
        family, socktype, proto, canonname, sockaddr = info
        ip_raw = sockaddr[0]
        if '%' in ip_raw:
            return (False, f'non-public IP {ip_raw} for {host}', None)
        try:
            ip = ipaddress.ip_address(ip_raw)
        except ValueError:
            return (False, f'non-public IP {ip_raw} for {host}', None)
        if _is_disallowed_ip(ip):
            return (False, f'non-public IP {ip_raw} for {host}', None)
        validated.append((family, socktype, proto, canonname, sockaddr))
    return (True, '', (host, port, validated))


def validate_public_https_url(url: str) -> tuple[bool, str]:
    ok, reason, _ = resolve_public_https_target(url)
    return (ok, reason)


def check_url(url: str, timeout: float = 15.0) -> tuple[str, int | str]:
    headers = {'User-Agent': USER_AGENT, 'Accept': 'text/html,application/xhtml+xml,*/*;q=0.8'}
    for method in ('HEAD', 'GET'):
        current = url
        retry_with_get = False
        for _ in range(MAX_REDIRECTS + 1):
            ok, reason, target = resolve_public_https_target(current)
            if not ok or target is None:
                if reason.startswith('dns-error:'):
                    return ('warn', reason)
                return ('fail', f'blocked target ({reason})')
            pinned_host, pinned_port, pinned_addrs = target
            opener = _build_pinned_opener(pinned_host, pinned_port, pinned_addrs)
            req = urllib.request.Request(current, headers=headers, method=method)
            try:
                with opener.open(req, timeout=timeout) as resp:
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
            except SecurityError as exc:
                return ('fail', f'security-block: {exc}')
            except ssl.SSLError as exc:
                return ('fail', f'SSLError: {exc}')
            except urllib.error.URLError as exc:
                if isinstance(exc.reason, SecurityError):
                    return ('fail', f'security-block: {exc.reason}')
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
