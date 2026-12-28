"""Unit tests for portfolio privacy and link integrity checkers."""
from pathlib import Path
import io
import os
from unittest import mock
import subprocess
import sys
import tempfile
import unittest
import zlib

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_external_links
import check_featured_work
import check_hiring_pdfs
import check_links
import check_privacy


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
                b'%%EOF\n'
            )
            good_cover = (
                b'%PDF-1.4\n'
                b'1 0 obj << /Type /Page >> endobj\n'
                b'2 0 obj << /URI (https://dramdass.com/) >> endobj\n'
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
            self.assertEqual(len(errors), 2)
            self.assertTrue(any('expected 1 page' in e for e in errors))
            self.assertTrue(any('missing Markdown link' in e for e in errors))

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


if __name__ == '__main__':
    unittest.main()
