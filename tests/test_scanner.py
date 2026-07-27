import contextlib
import io
import tempfile
import unittest
from pathlib import Path

from pvars.cli import main
from pvars.scanner import parse_declared, scan_text

SAMPLE = '''---
vars:
  - host
  - region
---
Connect to {{ host }} in {{ region }}.
'''

STRICT = '''---
vars:
  - host
  - region
---
Use {{ host }}.
'''

DECL_BLOCK = '''vars:
  - host
  - user
'''


class DeclarationTest(unittest.TestCase):
    def test_block_declarations(self):
        self.assertEqual(parse_declared(DECL_BLOCK), {'host', 'user'})

    def test_inline_declarations(self):
        self.assertEqual(parse_declared('vars: [host, user]'), {'host', 'user'})


class ScanTextTest(unittest.TestCase):
    def test_reports_no_unused_variable(self):
        result = scan_text(SAMPLE, Path('prompt.md'))
        self.assertEqual(result.declared, {'host', 'region'})
        self.assertEqual(result.unused, [])
        self.assertEqual(result.undeclared, [])

    def test_reports_missing_declaration(self):
        text = '''---
vars:
  - host
---
Use {{ host }} and {{ token }}.
'''
        result = scan_text(text, Path('prompt.md'))
        self.assertEqual(result.undeclared, ['token'])

    def test_without_front_matter_stays_quiet(self):
        result = scan_text('Use {{ host }}.', Path('prompt.md'))
        self.assertEqual(result.declared, set())
        self.assertEqual(result.undeclared, [])


class CliTest(unittest.TestCase):
    def test_strict_mode_exits_one(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'prompt.md'
            path.write_text(STRICT, encoding='utf-8')
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                code = main([str(path), '--strict'])
            self.assertEqual(code, 1)
            self.assertIn('unused: region', out.getvalue())

    def test_non_strict_mode_exits_zero(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'prompt.md'
            path.write_text(STRICT, encoding='utf-8')
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                code = main([str(path)])
            self.assertEqual(code, 0)


if __name__ == '__main__':
    unittest.main()
