import io
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import wordstat


class CountTests(unittest.TestCase):
    def test_count_text(self):
        self.assertEqual(wordstat.count_text("hello world\nfoo\n"), (2, 3, 16))

    def test_count_text_empty(self):
        self.assertEqual(wordstat.count_text(""), (0, 0, 0))

    def test_count_command_counts_utf8_characters(self):
        with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8") as f:
            f.write("é 猫\nc\n")
        try:
            with redirect_stdout(io.StringIO()) as output:
                self.assertEqual(wordstat.main(["count", f.name]), 0)
            self.assertEqual(output.getvalue(), "2 3 6\n")
        finally:
            os.unlink(f.name)

    def test_count_preserves_crlf(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "input.txt"
            path.write_bytes(b"a\r\n")
            with redirect_stdout(io.StringIO()) as output:
                self.assertEqual(wordstat.main(["count", str(path)]), 0)
            self.assertEqual(output.getvalue(), "1 1 3\n")

    def test_missing_file(self):
        with redirect_stderr(io.StringIO()) as errors:
            self.assertEqual(wordstat.main(["count", "/nonexistent/file"]), 1)
        self.assertIn("wordstat:", errors.getvalue())


if __name__ == "__main__":
    unittest.main()
