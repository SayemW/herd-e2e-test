import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "wordstat.py"


class CliTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "sample file.txt"

    def cli(self, *args):
        return subprocess.run(
            [sys.executable, "-X", "utf8", str(SCRIPT), *args],
            capture_output=True, encoding="utf-8", timeout=5,
        )

    def test_top_breaks_ties_before_truncating(self):
        self.path.write_text("z a b é\nb é b", encoding="utf-8")
        result = self.cli("top", "3", self.path)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.splitlines(), ["b 3", "é 2", "a 1"])

    def test_top_empty_results(self):
        for n, text in [("0", "word"), ("5", "")]:
            with self.subTest(n=n):
                self.path.write_text(text, encoding="utf-8")
                result = self.cli("top", n, self.path)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(result.stdout, "")

    def test_invalid_arguments(self):
        self.path.touch()
        for args in [("unknown",), ("top", "-1", self.path)]:
            with self.subTest(args=args):
                result = self.cli(*args)
                self.assertEqual(result.returncode, 2)
                self.assertIn("error:", result.stderr)
