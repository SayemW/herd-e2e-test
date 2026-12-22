import io
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

import wordstat


class EncodingTests(unittest.TestCase):
    def test_invalid_utf8(self):
        with tempfile.TemporaryDirectory() as directory:
            bad = Path(directory) / "invalid.txt"
            bad.write_bytes(b"\xff")
            good = Path(directory) / "words.txt"
            good.write_text("hello", encoding="utf-8")
            for args in (["count", str(bad)],
                         ["top", "1", str(good), "--stopwords", str(bad)]):
                with self.subTest(args=args):
                    stdout, stderr = io.StringIO(), io.StringIO()
                    with redirect_stdout(stdout), redirect_stderr(stderr):
                        status = wordstat.main(args)
                    self.assertEqual(status, 1)
                    self.assertEqual(stdout.getvalue(), "")
                    self.assertIn("wordstat:", stderr.getvalue())
                    self.assertIn("utf-8", stderr.getvalue())
