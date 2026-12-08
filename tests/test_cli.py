import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

from pvars.cli import main

SAMPLE = '''---
vars:
  - host
  - region
---
Use {{ host }}.
'''


class JsonReportTest(unittest.TestCase):
    def test_json_reports_unused_variable(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'prompt.md'
            path.write_text(SAMPLE, encoding='utf-8')
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                code = main([str(path), '--json'])
            payload = json.loads(out.getvalue())
            self.assertEqual(code, 0)
            self.assertEqual(payload[0]['unused'], ['region'])
            self.assertEqual(payload[0]['undeclared'], [])


if __name__ == '__main__':
    unittest.main()
