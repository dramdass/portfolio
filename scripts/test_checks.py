"""Unit tests for portfolio privacy and link integrity checkers."""
import io
import os
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
import unittest
from unittest import mock
import zlib

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_diagrams
import check_external_links
import check_featured_work
import check_hiring_pdfs
import check_links
import check_privacy
import render_diagrams


def _build_pdf(metadata: bytes = b'', stream_payload: bytes | None = None) -> bytes:
    body = b'%PDF-1.4\n1 0 obj\n<< ' + metadata + b' >>\nendobj\n'
    if stream_payload is not None:
        compressed = zlib.compress(stream_payload)
        body += (
            b'2 0 obj\n<< /Filter /FlateDecode /Length '
            + str(len(compressed)).encode()
            + b' >>\nstream\n'
            + compressed
            + b'\nendstream\nendobj\n'
        )
    body += b'%%EOF\n'
    return body


class PrivacyCheckTests(unittest.TestCase):
    def test_private_terms_come_from_outside_the_repository(self):
        term = 'zz' + 'example'
        for variable in ('PRIVACY_DENYLIST', 'PRIVACY_DENYLIST_FILE'):
            with self.subTest(variable), tempfile.TemporaryDirectory() as tmp:
                value = '# comment\n(?i)' + term + '\n'
                if variable.endswith('FILE'):
                    (Path(tmp) / 'list').write_text(value, encoding='utf-8')
                    value = str(Path(tmp) / 'list')
                with mock.patch.dict(os.environ, {variable: value}, clear=True):
                    hits = check_privacy.scan_text('notes.md', 'about ' + term.upper())
                self.assertEqual(hits, ['notes.md:1: forbidden private term'])

    def test_says_when_no_denylist_is_loaded(self):
        nothing = mock.patch.object(check_privacy, 'DENYLIST_FILE', 'does-not-exist')
        clean = mock.patch.object(check_privacy, 'scan_repo', return_value=(1, []))
        with nothing, clean, mock.patch.dict(os.environ, {}, clear=True):
            with mock.patch('sys.stderr', new_callable=io.StringIO) as err, mock.patch('sys.stdout', new_callable=io.StringIO):
                self.assertEqual(check_privacy.main(), 0)
            self.assertIn('NO PRIVATE DENYLIST LOADED', err.getvalue())
            os.environ['PRIVACY_REQUIRE_DENYLIST'] = '1'
            with self.assertRaisesRegex(SystemExit, 'NO PRIVATE DENYLIST LOADED'):
                check_privacy.main()

    def test_expanded_path_codename_and_token_patterns(self):
        samples = [
            ('/' + 'Users/alice/repo', 'local path'),
            ('/' + 'home/ubuntu/work', 'local path'),
            ('C:' + '\\' + 'Users' + '\\' + 'bob\\doc.md', 'local path'),
            ('sk-' + 'proj-' + 'AbCdEf123456', 'credential token'),
            ('gh' + 'o_' + 'A' * 24, 'credential token'),
            ('gh' + 's_' + 'B' * 24, 'credential token'),
            ('gh' + 'u_' + 'C' * 24, 'credential token'),
            ('gh' + 'r_' + 'D' * 24, 'credential token'),
            ('xo' + 'xb-' + '1234567890-abc', 'credential token'),
            ('xo' + 'xp-' + '1234567890-abc', 'credential token'),
        ]
        for payload, expected_label in samples:
            hits = check_privacy.scan_text('notes.yml', f'line: {payload}\n')
            self.assertEqual(len(hits), 1, f'Expected hit for {expected_label}')
            self.assertIn(expected_label, hits[0])

    def test_hits_do_not_echo_the_matched_value(self):
        token = 'sk-' + 'proj-' + 'AbCdEf123456'
        for hits in (
            check_privacy.scan_text('notes.md', token),
            check_privacy.scan_pdf_bytes('a.pdf', _build_pdf(b'', ('BT (' + token + ') Tj ET').encode())),
        ):
            self.assertTrue(hits)
            self.assertNotIn(token, ' '.join(hits))

    def test_scan_repo_fails_closed_on_names_encodings_and_unscannable_content(self):
        path = '/' + 'Users/alice'
        token = 'sk-' + 'proj-' + 'AbCdEf123456'
        encrypted = b'%PDF-1.4\n1 0 obj << /Encrypt 2 0 R >> endobj\n%%EOF\n'
        ascii85 = b'%PDF-1.4\n1 0 obj << /Filter [/ASCII85Decode /FlateDecode] >>\nstream\nx\nendstream\nendobj\n%%EOF\n'
        cases = {
            'filename': (token + '.md', b'clean\n'),
            'binary': ('blob.bin', b'\x00\x01' + path.encode()),
            'utf16': ('a.md', path.encode('utf-16')),
            'entity': ('a.md', ('&#47;' + 'Users&#47;alice').encode()),
            'zero-width': ('a.md', '/Us\u200bers/alice'.encode()),
            'pdf-hex': ('a.pdf', _build_pdf(b'/Author <' + path.encode().hex().encode() + b'>')),
            'pdf-octal': ('a.pdf', _build_pdf(b'', b'BT (\\057Users\\057alice) Tj ET')),
            'pdf-encrypted': ('a.pdf', encrypted),
            'pdf-filter': ('a.pdf', ascii85),
        }
        for label, (name, data) in cases.items():
            with self.subTest(label), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                subprocess.run(['git', 'init', '-q'], cwd=root, check=True)
                (root / name).write_bytes(data)
                subprocess.run(['git', 'add', '-f', '.'], cwd=root, check=True)
                _, hits = check_privacy.scan_repo(root)
                self.assertTrue(hits)
                self.assertNotIn(token, ' '.join(hits))

    def test_narrow_self_exclusions(self):
        secret_path = '/' + 'Users/leak'
        self.assertEqual(
            check_privacy.scan_text(
                'scripts/check_privacy.py',
                '# FORBIDDEN_PATTERNS_BEGIN\n' + secret_path + '\n# FORBIDDEN_PATTERNS_END\n',
            ),
            [],
        )
        self.assertEqual(
            len(check_privacy.scan_text('scripts/check_privacy.py', f'# accidental {secret_path}\n')),
            1,
        )
        self.assertEqual(
            check_privacy.scan_text(
                'demos/engineering-replays/scripts/test-replays.mjs',
                f' assert.doesNotMatch(html, /{secret_path}/)\n',
            ),
            [],
        )
        self.assertEqual(
            len(
                check_privacy.scan_text(
                    'demos/engineering-replays/scripts/test-replays.mjs',
                    f'const leaked = "{secret_path}"\n',
                )
            ),
            1,
        )

    def test_pdf_metadata_and_compressed_streams(self):
        clean_pdf = _build_pdf(b'/Title (Public Resume)', b'BT (Hello world) Tj ET')
        self.assertEqual(check_privacy.scan_pdf_bytes('clean.pdf', clean_pdf), [])

        meta_leak = _build_pdf(('/Author (/' + 'home/alice)').encode())
        meta_hits = check_privacy.scan_pdf_bytes('meta.pdf', meta_leak)
        self.assertEqual(len(meta_hits), 1)
        self.assertIn('local path', meta_hits[0])

        stream_token = ('sk-' + 'proj-' + '9876543210abcd').encode()
        stream_leak = _build_pdf(b'/Title (Doc)', b'BT (' + stream_token + b') Tj ET')
        stream_hits = check_privacy.scan_pdf_bytes('stream.pdf', stream_leak)
        self.assertEqual(len(stream_hits), 1)
        self.assertIn('credential token', stream_hits[0])

        split_tj = b'BT [(/' + b'Us) -15 (ers/alice)] TJ ET'
        tj_hits = check_privacy.scan_pdf_bytes('split.pdf', _build_pdf(b'', split_tj))
        self.assertEqual(len(tj_hits), 1)
        self.assertIn('local path', tj_hits[0])

    def test_scan_repo_covers_all_text_extensions_and_pdf(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            subprocess.run(['git', 'init', '-q'], cwd=root, check=True)
            (root / 'config.toml').write_text('path = "/' + 'home/user"\n', encoding='utf-8')
            (root / 'doc.pdf').write_bytes(_build_pdf(b'', ('BT (gh' + 'o_' + 'Z' * 24 + ') Tj ET').encode()))
            (root / 'README.md').write_text('Clean public readme.\n', encoding='utf-8')
            subprocess.run(['git', 'add', 'config.toml', 'doc.pdf', 'README.md'], cwd=root, check=True)
            scanned, hits = check_privacy.scan_repo(root)
            self.assertEqual(scanned, 3)
            self.assertEqual(len(hits), 2)

    def test_pdf_tounicode_cmap_decoding_zip_bomb_and_real_resume(self):
        # 1. Synthetic Chromium-style /ToUnicode CMap encoding a leaked local path via hex CIDs.
        secret = '/' + 'Users/leak'
        bfchar_lines = '\n'.join(f'<{i + 1:04X}> <{ord(ch):04X}>' for i, ch in enumerate(secret))
        cmap = (
            b'begincmap\n'
            + f'{len(secret)} beginbfchar\n{bfchar_lines}\nendbfchar\n'.encode()
            + b'endcmap\n'
        )
        hex_cids = ''.join(f'{i + 1:04X}' for i in range(len(secret))).encode()
        content = b'BT /F4 12 Tf <' + hex_cids + b'> Tj ET'
        cmap_z = zlib.compress(cmap)
        content_z = zlib.compress(content)
        cmap_pdf = (
            b'%PDF-1.4\n'
            b'1 0 obj << /Type /Page /Resources << /Font << /F4 2 0 R >> >> >> endobj\n'
            b'2 0 obj << /Type /Font /Subtype /Type0 /ToUnicode 3 0 R >> endobj\n'
            b'3 0 obj << /Filter /FlateDecode /Length ' + str(len(cmap_z)).encode() + b' >>\nstream\n' + cmap_z + b'\nendstream\nendobj\n'
            b'4 0 obj << /Filter /FlateDecode /Length ' + str(len(content_z)).encode() + b' >>\nstream\n' + content_z + b'\nendstream\nendobj\n'
            b'%%EOF\n'
        )
        hits = check_privacy.scan_pdf_bytes('cmap-leak.pdf', cmap_pdf)
        self.assertTrue(any('local path' in h for h in hits), hits)

        # 2. Zip-bomb stream exceeding max_stream_bytes must fail closed.
        bomb_pdf = _build_pdf(b'', b'A' * 4096)
        bomb_hits = check_privacy.scan_pdf_bytes('bomb.pdf', bomb_pdf, max_stream_bytes=512)
        self.assertTrue(any('oversize compressed PDF stream' in h for h in bomb_hits), bomb_hits)

        # 3. Real Chromium hiring PDF body text must decode cleanly ("Dennis Ramdass", "Upbound").
        real_resume = check_privacy.ROOT / 'hiring' / 'Dennis-Ramdass-Resume.pdf'
        decoded = '\n'.join(text for _, text in check_privacy.extract_pdf_text(real_resume.read_bytes()))
        self.assertIn('Dennis Ramdass', decoded)
        self.assertIn('Upbound', decoded)

    def test_scan_repo_rejects_symlinks(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            subprocess.run(['git', 'init', '-q'], cwd=root, check=True)
            (root / 'ok.md').write_text('Hello\n', encoding='utf-8')
            (root / 'link.md').symlink_to('ok.md')
            subprocess.run(['git', 'add', 'ok.md', 'link.md'], cwd=root, check=True)
            _, hits = check_privacy.scan_repo(root)
            self.assertTrue(any('tracked symlink' in h for h in hits), hits)

    def test_pdf_aggregate_decompression_cap_single_pass_and_file_size_limit(self):
        # 1. Aggregate decompressed PDF budget catches multi-stream zip bombs even when
        # each individual stream stays below max_stream_bytes.
        chunk = zlib.compress(b'A' * 400)
        parts = [b'%PDF-1.4\n']
        for obj_num in range(1, 5):
            parts.append(
                f'{obj_num} 0 obj\n<< /Filter /FlateDecode /Length {len(chunk)} >>\nstream\n'.encode()
                + chunk
                + b'\nendstream\nendobj\n'
            )
        parts.append(b'%%EOF\n')
        multi_stream_pdf = b''.join(parts)

        # Within aggregate budget -> passes and decompresses each stream exactly once.
        real_decompress = check_privacy._decompress_stream
        with mock.patch.object(check_privacy, '_decompress_stream', wraps=real_decompress) as spy:
            ok_hits = check_privacy.scan_pdf_bytes(
                'multi.pdf',
                multi_stream_pdf,
                max_stream_bytes=512,
                max_total_bytes=2000,
            )
        self.assertEqual(ok_hits, [])
        self.assertEqual(spy.call_count, 4)

        # Exceeding aggregate budget (4 * 400 = 1600 > 1000) fails closed.
        agg_hits = check_privacy.scan_pdf_bytes(
            'multi-bomb.pdf',
            multi_stream_pdf,
            max_stream_bytes=512,
            max_total_bytes=1000,
        )
        self.assertTrue(any('aggregate decompressed PDF streams' in h for h in agg_hits), agg_hits)

        # 2. scan_repo enforces bounded per-file raw byte limit.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            subprocess.run(['git', 'init', '-q'], cwd=root, check=True)
            (root / 'big.md').write_text('x' * 512, encoding='utf-8')
            subprocess.run(['git', 'add', 'big.md'], cwd=root, check=True)
            _, size_hits = check_privacy.scan_repo(root, max_file_bytes=256)
            self.assertTrue(any('exceeds maximum scan size' in h for h in size_hits), size_hits)


class LinkCheckTests(unittest.TestCase):
    def test_uri_scheme_allowlist(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            doc = root / 'README.md'
            doc.write_text('# Title\n', encoding='utf-8')
            tracked = {'README.md'}

            for allowed in ('https://example.com', 'http://example.com', 'mailto:test@example.com'):
                errs: list[str] = []
                check_links.check_target('README.md', 1, allowed, doc, errs, root, tracked)
                self.assertEqual(errs, [], allowed)

            for blocked in (
                'javascript:alert(1)',
                'JavaScript:alert(1)',
                'java&#x09;script:alert(1)',
                'data:text/html,<script>alert(1)</script>',
                'file:///etc/passwd',
                '//evil.example/payload',
            ):
                errs = []
                check_links.check_target('README.md', 1, blocked, doc, errs, root, tracked)
                self.assertEqual(len(errs), 1, f'Expected rejection for {blocked}')

    def test_fence_tracking_in_anchors_and_links(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            subprocess.run(['git', 'init', '-q'], cwd=root, check=True)
            md = '\n'.join([
                '# Real Heading',
                '',
                '````markdown',
                '```bash',
                '# shell-comment-not-anchor',
                '[bad-link](javascript:alert(1))',
                '```',
                '# still-inside-four-backtick-fence',
                '````',
                '',
                '~~~bash',
                '```',
                '# still-inside-tilde-fence',
                '[also-fenced](missing-file.md)',
                '~~~',
                '',
                '[valid](#real-heading)',
            ]) + '\n'
            doc = root / 'doc.md'
            doc.write_text(md, encoding='utf-8')
            subprocess.run(['git', 'add', 'doc.md'], cwd=root, check=True)

            found = check_links.anchors(doc)
            self.assertEqual(found, {'real-heading'})
            count, errors = check_links.check_repo(root)
            self.assertEqual(count, 1)
            self.assertEqual(errors, [])

            # Linking to a fenced shell comment must fail missing heading/anchor.
            errs: list[str] = []
            check_links.check_target('doc.md', 17, '#shell-comment-not-anchor', doc, errs, root, {'doc.md'})
            self.assertEqual(len(errs), 1)
            self.assertIn('missing heading/anchor', errs[0])

    def test_repo_root_relative_link_accepted(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            sub = root / 'case-studies'
            sub.mkdir()
            doc = sub / 'study.md'
            doc.write_text('[Root](..)\n[Root slash](../)\n', encoding='utf-8')
            tracked = {'case-studies/study.md'}

            for target in ('..', '../'):
                errs: list[str] = []
                check_links.check_target('case-studies/study.md', 1, target, doc, errs, root, tracked)
                self.assertEqual(errs, [], target)

            outside_errs: list[str] = []
            check_links.check_target('case-studies/study.md', 1, '../..', doc, outside_errs, root, tracked)
            self.assertEqual(len(outside_errs), 1)
            self.assertIn('outside repository', outside_errs[0])

    def test_ref_autolink_unquoted_html_and_symlinks_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            subprocess.run(['git', 'init', '-q'], cwd=root, check=True)
            bad = '\n'.join([
                '[ref]: javascript:alert(1)',
                '<javascript:alert(2)>',
                '<a href=javascript:alert(3)>bad</a>',
                '[ang](<javascript:alert(4)>)',
            ]) + '\n'
            (root / 'bad.md').write_text(bad, encoding='utf-8')
            (root / 'sym.md').symlink_to('bad.md')
            subprocess.run(['git', 'add', 'bad.md', 'sym.md'], cwd=root, check=True)
            _, errors = check_links.check_repo(root)
            self.assertEqual(sum('disallowed URI scheme' in e for e in errors), 4, errors)
            self.assertTrue(any('tracked symlink' in e for e in errors), errors)
            # Intermediate symlink directory components rejected in both check_target and check_repo.
            real_dir = root / 'real_dir'
            real_dir.mkdir()
            (real_dir / 'target.md').write_text('# Target\n', encoding='utf-8')
            (root / 'sym_dir').symlink_to(real_dir)
            (root / 'README.md').write_text('[via-sym](sym_dir/target.md)\n[via-dotdot](sym_dir/../README.md)\n', encoding='utf-8')
            tracked_sym = {'README.md', 'real_dir/target.md', 'sym_dir/target.md'}
            for link_target in ('sym_dir/target.md', 'sym_dir/../README.md'):
                sym_errs: list[str] = []
                check_links.check_target('README.md', 1, link_target, root / 'README.md', sym_errs, root, tracked_sym)
                self.assertTrue(any('symlink target not permitted' in e for e in sym_errs), (link_target, sym_errs))


class HiringPdfAndExternalLinkTests(unittest.TestCase):
    def test_hiring_pdf_parity_detects_missing_uri_and_page_count(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            hiring = root / 'hiring'
            hiring.mkdir()
            (hiring / 'Dennis-Ramdass-Resume.md').write_text(
                '[Site](https://dramdass.com) [GitHub](https://github.com/dramdass/portfolio)\n',
                encoding='utf-8',
            )
            (hiring / 'Dennis-Ramdass-Cover-Letter.md').write_text(
                '[Site](https://dramdass.com)\n',
                encoding='utf-8',
            )
            good_resume = (
                b'%PDF-1.4\n'
                b'1 0 obj << /Type /Page >> endobj\n'
                b'2 0 obj << /Type /Page >> endobj\n'
                b'3 0 obj << /URI (https://dramdass.com/) >> endobj\n'
                b'4 0 obj << /URI (https://github.com/dramdass/portfolio) >> endobj\n'
                b'5 0 obj << >>\nstream\nBT (Site GitHub) Tj ET\nendstream\nendobj\n'
                b'%%EOF\n'
            )
            good_cover = (
                b'%PDF-1.4\n'
                b'1 0 obj << /Type /Page >> endobj\n'
                b'2 0 obj << /URI (https://dramdass.com/) >> endobj\n'
                b'3 0 obj << >>\nstream\nBT (Site) Tj ET\nendstream\nendobj\n'
                b'%%EOF\n'
            )
            (hiring / 'Dennis-Ramdass-Resume.pdf').write_bytes(good_resume)
            (hiring / 'Dennis-Ramdass-Cover-Letter.pdf').write_bytes(good_cover)
            self.assertEqual(check_hiring_pdfs.check_hiring_pdfs(root, require_git_history=False), [])

            # Extra stale URI in PDF must fail symmetric parity; hex + escaped parens must parse.
            extra_cover = (
                b'%PDF-1.4\n1 0 obj << /Type /Page >> endobj\n'
                b'2 0 obj << /URI (https://dramdass.com/) >> endobj\n'
                b'3 0 obj << /URI <68747470733a2f2f65787472612e6578616d706c65> >> endobj\n%%EOF\n'
            )
            (hiring / 'Dennis-Ramdass-Cover-Letter.pdf').write_bytes(extra_cover)
            extra_errors = check_hiring_pdfs.check_hiring_pdfs(root, require_git_history=False)
            self.assertTrue(any('stale extra URI' in e for e in extra_errors), extra_errors)

            # Missing URI and wrong page count must fail.
            bad_cover = b'%PDF-1.4\n1 0 obj << /Type /Page >> endobj\n2 0 obj << /Type /Page >> endobj\n%%EOF\n'
            (hiring / 'Dennis-Ramdass-Cover-Letter.pdf').write_bytes(bad_cover)
            errors = check_hiring_pdfs.check_hiring_pdfs(root, require_git_history=False)
            self.assertEqual(len(errors), 3)
            self.assertTrue(any('expected 1 page' in e for e in errors))
            self.assertTrue(any('missing Markdown link' in e for e in errors))
            self.assertTrue(any('body text differs' in e for e in errors))

            # Same links and page count, but the Markdown body moved on without the PDF.
            (hiring / 'Dennis-Ramdass-Cover-Letter.pdf').write_bytes(good_cover)
            (hiring / 'Dennis-Ramdass-Cover-Letter.md').write_text(
                '[Site](https://dramdass.com)\n\nA new claim.\n', encoding='utf-8'
            )
            drift = check_hiring_pdfs.check_hiring_pdfs(root, require_git_history=False)
            self.assertEqual(len(drift), 1, drift)
            self.assertIn('body text differs', drift[0])

    def test_external_url_extractor_and_ssrf_guard(self):
        md = '\n'.join([
            'See [live](https://dramdass.com/portfolio/).',
            '```md',
            '[fenced](https://example.invalid/ignore)',
            '```',
            'And [repo](https://github.com/dramdass/portfolio) plus <https://example.org/auto>.',
            '[ref]: https://example.net/ref',
        ])
        self.assertEqual(
            check_external_links.extract_external_urls(md),
            {
                'https://dramdass.com/portfolio/',
                'https://github.com/dramdass/portfolio',
                'https://example.org/auto',
                'https://example.net/ref',
            },
        )
        ok_http, reason_http = check_external_links.validate_public_https_url('http://example.com')
        self.assertFalse(ok_http)
        self.assertIn('unsafe scheme', reason_http)
        ok_priv, reason_priv = check_external_links.validate_public_https_url('https://127.0.0.1/')
        self.assertFalse(ok_priv)
        self.assertIn('non-public IP', reason_priv)
        status, detail = check_external_links.check_url('https://127.0.0.1/')
        self.assertEqual(status, 'fail')
        self.assertIn('blocked target', str(detail))

    def test_external_url_nat64_credentials_malformed_port_and_pinned_ip(self):
        # 1. Credentials, percent-encoded/scoped hosts, and malformed/out-of-range ports rejected.
        for bad_url, expected in (
            ('https://user:pass@example.com/', 'credentials'),
            ('https://user@example.com/', 'credentials'),
            ('https://[fe80::1%25eth0]/', 'percent-encoded'),
            ('https://exa%6dple.com/', 'percent-encoded'),
            ('https://example.com:99999/', 'invalid port'),
            ('https://example.com:0/', 'invalid port'),
            ('https://example.com:notaport/', 'invalid port'),
        ):
            ok, reason = check_external_links.validate_public_https_url(bad_url)
            self.assertFalse(ok, bad_url)
            self.assertIn(expected, reason, bad_url)

        # 2. NAT64, IPv4-mapped, 6to4, Teredo, link-local, CGNAT, and private IPs rejected.
        disallowed_ips = [
            ('64:ff9b::127.0.0.1', socket.AF_INET6),
            ('64:ff9b::8.8.8.8', socket.AF_INET6),
            ('64:ff9b:1::10.0.0.1', socket.AF_INET6),
            ('::ffff:127.0.0.1', socket.AF_INET6),
            ('2002:7f00:0001::1', socket.AF_INET6),
            ('2001:0:4136:e378:8000:63bf:3fff:fdd2', socket.AF_INET6),
            ('100.64.0.1', socket.AF_INET),
            ('169.254.169.254', socket.AF_INET),
            ('10.0.0.1', socket.AF_INET),
            ('::1', socket.AF_INET6),
        ]
        for ip_text, family in disallowed_ips:
            sockaddr = (ip_text, 443, 0, 0) if family == socket.AF_INET6 else (ip_text, 443)
            fake_infos = [(family, socket.SOCK_STREAM, 6, '', sockaddr)]
            with mock.patch.object(check_external_links.socket, 'getaddrinfo', return_value=fake_infos):
                ok, reason = check_external_links.validate_public_https_url('https://public.example/')
            self.assertFalse(ok, f'Expected rejection for {ip_text}')
            self.assertIn('non-public IP', reason, ip_text)

        # 3. Pinned-IP HTTPSConnection connects directly to the validated sockaddr with server_hostname=host
        # without re-resolving DNS and ignores proxy env vars.
        pinned_sockaddr = ('93.184.216.34', 443)
        fake_infos = [(socket.AF_INET, socket.SOCK_STREAM, 6, '', pinned_sockaddr)]
        connected_to: list[tuple] = []
        wrapped_sni: list[str] = []

        class _FakeSocket:
            def settimeout(self, t):
                pass
            def connect(self, addr):
                connected_to.append(addr)
            def close(self):
                pass

        class _FakeContext:
            def wrap_socket(self, sock, server_hostname=None):
                wrapped_sni.append(server_hostname)
                return sock

        with (
            mock.patch.dict(os.environ, {'HTTPS_PROXY': 'http://127.0.0.1:8888', 'https_proxy': 'http://127.0.0.1:8888'}),
            mock.patch.object(check_external_links.socket, 'getaddrinfo', return_value=fake_infos) as mock_dns,
            mock.patch.object(check_external_links.socket, 'socket', return_value=_FakeSocket()),
        ):
            ok, reason, target = check_external_links.resolve_public_https_target('https://example.com/path')
            self.assertTrue(ok, reason)
            self.assertIsNotNone(target)
            pinned_host, pinned_port, pinned_addrs = target
            opener = check_external_links._build_pinned_opener(pinned_host, pinned_port, pinned_addrs)
            # Confirm no proxy handler intercepts HTTPS (even with HTTPS_PROXY set) and HTTP/File handlers are absent.
            self.assertEqual(
                [type(h) for h in opener.handle_open['https']],
                [check_external_links._PinnedHTTPSHandler],
            )
            self.assertNotIn('http', opener.handle_open)
            self.assertNotIn('file', opener.handle_open)

            conn = check_external_links._PinnedHTTPSConnection(
                'example.com',
                pinned_host=pinned_host,
                pinned_port=pinned_port,
                pinned_addrs=pinned_addrs,
                context=_FakeContext(),
            )
            conn.connect()
            self.assertEqual(connected_to, [pinned_sockaddr])
            self.assertEqual(wrapped_sni, ['example.com'])
            # DNS was resolved only once during target validation, never during connect().
            self.assertEqual(mock_dns.call_count, 1)

            # Host mismatch on pinned connection raises distinct SecurityError (not downgraded to warn).
            bad_conn = check_external_links._PinnedHTTPSConnection(
                'other.example',
                pinned_host=pinned_host,
                pinned_port=pinned_port,
                pinned_addrs=pinned_addrs,
                context=_FakeContext(),
            )
            with self.assertRaises(check_external_links.SecurityError):
                bad_conn.connect()

            # check_url returns ('fail', ...) when opener raises SecurityError (never downgraded to 'warn').
            class _SecFailOpener:
                def open(self, req, timeout=15.0):
                    raise check_external_links.SecurityError('pinned host mismatch')

            with mock.patch.object(check_external_links, '_build_pinned_opener', return_value=_SecFailOpener()):
                sec_status, sec_detail = check_external_links.check_url('https://example.com/path')
            self.assertEqual(sec_status, 'fail')
            self.assertIn('security-block', str(sec_detail))

        # 4. Case-insensitive scheme extraction catches HTTP:// and http:// outside fences, and collects featured-work.json.
        extracted = check_external_links.extract_external_urls(
            '[plain](http://insecure.example/a) [upper](HTTP://INSECURE.EXAMPLE/b) [upsec](HTTPS://example.org/c)\n'
            '```\n[fenced](http://ignored.example/x)\n```\n'
        )
        self.assertEqual(
            extracted,
            {'http://insecure.example/a', 'HTTP://INSECURE.EXAMPLE/b', 'HTTPS://example.org/c'},
        )
        http_status, _ = check_external_links.check_url('HTTP://insecure.example/a')
        self.assertEqual(http_status, 'fail')
        repo_urls = check_external_links.collect_repo_external_urls(check_external_links.ROOT)
        self.assertTrue(any('featured-work.json' in srcs for srcs in repo_urls.values()))

    def test_featured_work_manifest_and_url_allowlist(self):
        import json
        manifest = json.loads((check_featured_work.ROOT / 'featured-work.json').read_text(encoding='utf-8'))
        self.assertEqual(check_featured_work.validate_featured_work(manifest, check_featured_work.ROOT), [])
        bad = json.loads(json.dumps(manifest))
        bad['items'][0]['links'].append({'label': 'Bad', 'href': 'javascript:alert(1)'})
        errs = check_featured_work.validate_featured_work(bad, check_featured_work.ROOT)
        self.assertTrue(any('disallowed href' in e for e in errs), errs)
        bad_missing = json.loads(json.dumps(manifest))
        bad_missing['items'][0]['links'].append({
            'label': 'Missing',
            'href': 'https://github.com/dramdass/portfolio/blob/main/case-studies/does-not-exist.md',
            'external': True,
        })
        errs_missing = check_featured_work.validate_featured_work(bad_missing, check_featured_work.ROOT)
        self.assertTrue(any('missing portfolio file' in e for e in errs_missing), errs_missing)
        bad_lab = json.loads(json.dumps(manifest))
        bad_lab['featured_labs'][0]['href'] = 'https://evil.example/'
        bad_lab['featured_labs'][0]['visual'] = '<svg>'
        errs_lab = check_featured_work.validate_featured_work(bad_lab, check_featured_work.ROOT)
        self.assertTrue(any('disallowed href' in e for e in errs_lab), errs_lab)
        self.assertTrue(any('invalid visual' in e for e in errs_lab), errs_lab)

        bad_types = json.loads(json.dumps(manifest))
        bad_types['items'][0]['kicker'] = 'x' * 121
        bad_types['items'][0]['stat'] = ' ' * 80 + 'ok'
        bad_types['items'][0]['links'][0]['external'] = 'true'
        bad_types['items'][0]['links'][0]['min_depth'] = True
        errs_types = check_featured_work.validate_featured_work(bad_types, check_featured_work.ROOT)
        self.assertTrue(any('kicker' in e for e in errs_types), errs_types)
        self.assertTrue(any('invalid stat' in e for e in errs_types), errs_types)
        self.assertTrue(any('external must be bool' in e for e in errs_types), errs_types)
        self.assertTrue(any('min_depth' in e for e in errs_types), errs_types)

        minimal = json.loads(json.dumps(manifest))
        minimal.pop('deep_highlights', None)
        for item in minimal['items']:
            item.pop('overview', None)
            item.pop('deep', None)
            for link in item['links']:
                link.pop('min_depth', None)
        self.assertEqual(check_featured_work.validate_featured_work(minimal, check_featured_work.ROOT), [])

        # Round 2 featured-work hardening: trailing newlines, //, .., credentials, encoded traversal, backslashes.
        bad_hrefs = [
            '//evil.example/payload',
            '/labs/../secret',
            '/labs//double',
            '/labs/ok\n',
            '/labs/ok\\bad',
            '/labs/%2e%2e/secret',
            '/labs/%2f/bad',
            'https://github.com/dramdass/../evil/repo',
            'https://github.com/dramdass/%2e%2e/evil',
            'https://github.com/thinking-machines-lab/../evil/repo',
            'https://github.com/dramdass/portfolio\n',
            'https://user:pass@github.com/dramdass/portfolio',
            'https://github.com@evil.example/dramdass/',
            'https://github.com:8443/dramdass/portfolio',
            'https://github.com/dramdass/portfolio\\evil',
        ]
        for bad_href in bad_hrefs:
            m_bad = json.loads(json.dumps(manifest))
            m_bad['items'][0]['links'].append({'label': 'Attack', 'href': bad_href})
            errs_bad = check_featured_work.validate_featured_work(m_bad, check_featured_work.ROOT)
            self.assertTrue(errs_bad, f'Expected rejection for link href {bad_href!r}')

        for bad_lab_href in ('/labs/ok\n', '/labs/../x', '/labs//x', '/labs/%2e%2e/x', '/labs/x\\y'):
            m_bad = json.loads(json.dumps(manifest))
            m_bad['featured_labs'][0]['href'] = bad_lab_href
            errs_bad = check_featured_work.validate_featured_work(m_bad, check_featured_work.ROOT)
            self.assertTrue(errs_bad, f'Expected rejection for lab href {bad_lab_href!r}')

        m_nl_id = json.loads(json.dumps(manifest))
        m_nl_id['items'][0]['id'] = 'valid-id\n'
        self.assertTrue(check_featured_work.validate_featured_work(m_nl_id, check_featured_work.ROOT))


class FeaturedWorkSiteParityTests(unittest.TestCase):
    """The site validates in JavaScript; anything it rejects must also fail here."""

    def test_rejects_what_the_site_rejects(self):
        import json
        base = json.loads((check_featured_work.ROOT / 'featured-work.json').read_text(encoding='utf-8'))

        def edit(change):
            manifest = json.loads(json.dumps(base))
            change(manifest)
            return json.dumps(manifest, ensure_ascii=False)

        def title(value):
            return lambda d: d['items'][0].__setitem__('title', value)

        cases = {
            'utf16-length': edit(title('\U0001F600' * 61)),
            'bom-only': edit(title('\ufeff')),
            'bom-href': edit(lambda d: d['items'][0]['links'][0].__setitem__(
                'href', 'https://github.com/dramdass/portfolio\ufeff')),
            'nan': edit(lambda d: d.__setitem__('extra', float('nan'))),
            'too-big': edit(lambda d: d.__setitem__('extra', 'a' * 70000)),
        }
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'featured-work.json'
            for label, text in cases.items():
                with self.subTest(label):
                    path.write_text(text, encoding='utf-8')
                    data, errors = check_featured_work.load_manifest(path)
                    if not errors:
                        errors = check_featured_work.validate_featured_work(data, None)
                    self.assertTrue(errors)


class DiagramCheckTests(unittest.TestCase):
    def test_validate_svg_file_accepts_valid_and_rejects_broken_or_unsafe(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            good = root / 'good.svg'
            good.write_text(
                '<svg xmlns="http://www.w3.org/2000/svg" width="800" height="400" '
                'viewBox="0 0 800 400" role="img"><title>Sample diagram</title>'
                '<text x="10" y="20">one = 1</text></svg>\n',
                encoding='utf-8',
            )
            self.assertEqual(check_diagrams.validate_svg_file(good), [])

            cases = [
                ('badxml.svg', '<svg><unclosed>', 'invalid XML'),
                (
                    'fakesvg.svg',
                    '<fakesvg width="100" height="100" viewBox="0 0 100 100" role="img"><faketitle>T</faketitle></fakesvg>',
                    'root element must be <svg>',
                ),
                (
                    'unsized.svg',
                    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 400" role="img"><title>T</title></svg>',
                    'missing explicit width',
                ),
                (
                    'nan.svg',
                    '<svg xmlns="http://www.w3.org/2000/svg" width="nan" height="100" viewBox="0 0 100 100" role="img"><title>T</title></svg>',
                    'finite positive',
                ),
                (
                    'badvb.svg',
                    '<svg xmlns="http://www.w3.org/2000/svg" width="100" height="100" viewBox="garbage" role="img"><title>T</title></svg>',
                    'viewBox must have four numbers',
                ),
                (
                    'norole.svg',
                    '<svg xmlns="http://www.w3.org/2000/svg" width="100" height="100" viewBox="0 0 100 100"><title>T</title></svg>',
                    'missing role="img"',
                ),
                (
                    'notitle.svg',
                    '<svg xmlns="http://www.w3.org/2000/svg" width="100" height="100" viewBox="0 0 100 100" role="img"></svg>',
                    'missing accessible <title>',
                ),
                (
                    'script.svg',
                    '<svg xmlns="http://www.w3.org/2000/svg" width="100" height="100" viewBox="0 0 100 100" role="img"><title>T</title><script>alert(1)</script></svg>',
                    'disallowed <script>',
                ),
                (
                    'fo.svg',
                    '<svg xmlns="http://www.w3.org/2000/svg" width="100" height="100" viewBox="0 0 100 100" role="img"><title>T</title><foreignObject/></svg>',
                    'disallowed <foreignobject>',
                ),
                (
                    'onclick.svg',
                    '<svg xmlns="http://www.w3.org/2000/svg" width="100" height="100" viewBox="0 0 100 100" role="img"><title>T</title><rect onclick="alert(1)"/></svg>',
                    'disallowed event handler',
                ),
                (
                    'entity_js.svg',
                    '<svg xmlns="http://www.w3.org/2000/svg" width="100" height="100" viewBox="0 0 100 100" role="img"><title>T</title><a href="&#x6a;avascript:alert(1)"/></svg>',
                    'disallowed external or active URL',
                ),
                (
                    'entity_ext.svg',
                    '<svg xmlns="http://www.w3.org/2000/svg" width="100" height="100" viewBox="0 0 100 100" role="img"><title>T</title><image href="&#x68;ttps://evil.example/a.png"/></svg>',
                    'disallowed external or active URL',
                ),
                (
                    'ext_url.svg',
                    '<svg xmlns="http://www.w3.org/2000/svg" width="100" height="100" viewBox="0 0 100 100" role="img"><title>T</title><rect fill="url(https://evil.example/g)"/></svg>',
                    'disallowed external url()',
                ),
                (
                    'doctype.svg',
                    '<!DOCTYPE svg PUBLIC "-//W3C//DTD SVG 1.1//EN" "http://www.w3.org/Graphics/SVG/1.1/DTD/svg11.dtd"><svg xmlns="http://www.w3.org/2000/svg" width="100" height="100" viewBox="0 0 100 100" role="img"><title>T</title></svg>',
                    'disallowed XML DOCTYPE/ENTITY',
                ),
                (
                    'entity_lower.svg',
                    '<!doctype svg [<!entity xxe "boom">]><svg xmlns="http://www.w3.org/2000/svg" width="100" height="100" viewBox="0 0 100 100" role="img"><title>T</title></svg>',
                    'disallowed XML DOCTYPE/ENTITY',
                ),
                (
                    'xml_stylesheet_pi.svg',
                    '<?xml-stylesheet type="text/css" href="https://evil.example/x.css"?><svg xmlns="http://www.w3.org/2000/svg" width="100" height="100" viewBox="0 0 100 100" role="img"><title>T</title></svg>',
                    'disallowed XML processing instruction',
                ),
                (
                    'xhtml_meta.svg',
                    '<svg xmlns="http://www.w3.org/2000/svg" xmlns:xhtml="http://www.w3.org/1999/xhtml" width="100" height="100" viewBox="0 0 100 100" role="img"><title>T</title><xhtml:meta http-equiv="refresh" content="0;url=https://evil.example"/></svg>',
                    'disallowed XML namespace',
                ),
                (
                    'forbidden_media.svg',
                    '<svg xmlns="http://www.w3.org/2000/svg" width="100" height="100" viewBox="0 0 100 100" role="img"><title>T</title><video/><audio/><discard/></svg>',
                    'disallowed <video>',
                ),
                (
                    'inline_style.svg',
                    '<svg xmlns="http://www.w3.org/2000/svg" width="100" height="100" viewBox="0 0 100 100" role="img"><title>T</title><rect style="fill:image-set(url(https://evil.example/a.png))"/></svg>',
                    'disallowed inline style attribute',
                ),
                (
                    'css_image_set.svg',
                    '<svg xmlns="http://www.w3.org/2000/svg" width="100" height="100" viewBox="0 0 100 100" role="img"><title>T</title><rect fill="image-set(a)"/></svg>',
                    'disallowed CSS image function',
                ),
            ]
            # Standard <?xml version="1.0"?> declaration remains accepted.
            xml_decl = root / 'xml_decl.svg'
            xml_decl.write_text(
                '<?xml version="1.0" encoding="UTF-8"?>\n'
                '<svg xmlns="http://www.w3.org/2000/svg" width="100" height="100" viewBox="0 0 100 100" role="img"><title>T</title></svg>\n',
                encoding='utf-8',
            )
            self.assertEqual(check_diagrams.validate_svg_file(xml_decl), [])
            for name, payload, expected in cases:
                p = root / name
                p.write_text(payload, encoding='utf-8')
                errs = check_diagrams.validate_svg_file(p)
                self.assertTrue(any(expected in e for e in errs), f'{name}: {errs}')

            sym = root / 'sym.svg'
            sym.symlink_to(good)
            sym_errs = check_diagrams.validate_svg_file(sym)
            self.assertTrue(any('symlink' in e for e in sym_errs), sym_errs)

            # Oversize SVG rejected prior to XML parsing.
            oversize_errs = check_diagrams.validate_svg_file(good, max_bytes=32)
            self.assertTrue(any('byte limit' in e for e in oversize_errs), oversize_errs)

            # Non-regular file (FIFO) rejected without blocking.
            fifo = root / 'pipe.svg'
            os.mkfifo(fifo)
            fifo_errs = check_diagrams.validate_svg_file(fifo)
            self.assertTrue(any('not a regular file' in e for e in fifo_errs), fifo_errs)

    def test_renderer_error_handling_and_repo_parity(self):
        with self.assertRaises(ValueError):
            render_diagrams.render_spec({'kind': 'unknown'})
        with self.assertRaises(ValueError):
            render_diagrams.render_diagram({
                'width': 400,
                'height': 200,
                'kicker': 'Test',
                'title': 'Dup',
                'desc': 'Dup',
                'nodes': [
                    {'id': 'a', 'x': 10, 'y': 100, 'w': 80, 'h': 40, 'title': 'A'},
                    {'id': 'a', 'x': 110, 'y': 100, 'w': 80, 'h': 40, 'title': 'B'},
                ],
                'edges': [],
            })
        self.assertEqual(check_diagrams.main(), 0)

        # render_diagrams safe I/O: rejects symlinks, FIFOs, oversize files, and writes atomically.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            real = root / 'real.json'
            real.write_text('{"ok": true}\n', encoding='utf-8')
            sym = root / 'sym.json'
            sym.symlink_to(real)
            with self.assertRaises(ValueError):
                render_diagrams._read_regular_utf8(sym)
            with self.assertRaises(ValueError):
                render_diagrams._read_regular_utf8(real, max_bytes=4)
            fifo = root / 'pipe.json'
            os.mkfifo(fifo)
            with self.assertRaises(ValueError):
                render_diagrams._read_regular_utf8(fifo)
            out_svg = root / 'out.svg'
            render_diagrams._write_atomic_utf8(out_svg, '<svg/>')
            self.assertEqual(out_svg.read_text(encoding='utf-8'), '<svg/>')
            sym_out = root / 'sym_out.svg'
            sym_out.symlink_to(out_svg)
            with self.assertRaises(ValueError):
                render_diagrams._write_atomic_utf8(sym_out, '<svg>bad</svg>')
            self.assertEqual(out_svg.read_text(encoding='utf-8'), '<svg/>')


if __name__ == '__main__':
    unittest.main()
