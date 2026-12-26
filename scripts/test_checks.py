"""Unit tests for portfolio privacy and link integrity checkers."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import zlib

sys.path.insert(0, str(Path(__file__).resolve().parent))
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
    def test_expanded_path_codename_and_token_patterns(self):
        samples = [
            ('/' + 'Users/alice/repo', 'local path'),
            ('/' + 'home/ubuntu/work', 'local path'),
            ('C:' + '\\' + 'Users' + '\\' + 'bob\\doc.md', 'local path'),
            ('project ' + 'champagne', 'private codename'),
            ('project_' + 'champagne', 'private codename'),
            ('project-' + 'champagne', 'private codename'),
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


if __name__ == '__main__':
    unittest.main()
