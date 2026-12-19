import io
import os
from contextlib import redirect_stdout
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import wordstat


class CountTests(unittest.TestCase):
    def test_count_text(self):
        self.assertEqual(wordstat.count_text("hello world\nfoo\n"), (2, 3, 16))

    def test_count_text_empty(self):
        self.assertEqual(wordstat.count_text(""), (0, 0, 0))

    def test_count_command(self):
        with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8") as f:
            f.write("a b\nc\n")
        try:
            self.assertEqual(wordstat.main(["count", f.name]), 0)
        finally:
            os.unlink(f.name)

    def test_count_preserves_crlf_characters(self):
        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "input.txt")
            with open(path, "wb") as handle:
                handle.write(b"a\r\nb\r\n")
            with redirect_stdout(io.StringIO()) as output:
                self.assertEqual(wordstat.main(["count", path]), 0)
            self.assertEqual(output.getvalue(), "2 2 6\n")

    def test_missing_file(self):
        self.assertEqual(wordstat.main(["count", "/nonexistent/file"]), 1)


if __name__ == "__main__":
    unittest.main()
