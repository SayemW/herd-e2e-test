import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "wordstat.py"


class WordstatTests(unittest.TestCase):
    def run_cli(self, *args, text="", cwd=None):
        return subprocess.run(
            [sys.executable, str(SCRIPT), *args],
            input=text, cwd=cwd, capture_output=True, encoding="utf-8", timeout=5,
        )

    def test_help(self):
        result = self.run_cli("--help")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("usage: wordstat", result.stdout)

    def test_unknown_command(self):
        result = self.run_cli("unknown")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("unknown", result.stderr)

    def test_count_file(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "sample text.txt"
            for text, expected in [
                ("", ["0", "0", "0"]),
                ("a\r\nb", ["1", "2", "4"]),
                ("one  two\n\ncafé\n", ["3", "3", "15"]),
                ("a\tb c\n", ["1", "3", "6"]),
            ]:
                with self.subTest(text=text):
                    path.write_bytes(text.encode("utf-8"))
                    result = self.run_cli("count", str(path))
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertEqual(result.stdout, " ".join(expected) + "\n")

    def test_top(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "words.txt"
            path.write_bytes(b"b a c c d d c")
            for n, expected in [
                ("0", ""),
                ("3", "3 c\n2 d\n1 a\n"),
                ("8", "3 c\n2 d\n1 a\n1 b\n"),
            ]:
                with self.subTest(n=n):
                    result = self.run_cli("top", n, str(path))
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertEqual(result.stdout, expected)
            self.assertNotEqual(self.run_cli("top", "-1", str(path)).returncode, 0)

    def test_stdin(self):
        for suffix in [[], ["-"]]:
            for command, expected in [
                (["count"], "0 3 5\n"),
                (["top", "1"], "2 a\n"),
            ]:
                with self.subTest(command=command, suffix=suffix):
                    result = self.run_cli(*command, *suffix, text="b a a")
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertEqual(result.stdout, expected)

    def test_filters(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "stopwords.txt"
            path.write_bytes(b"THE\n\nand\n")
            flags = ["--stopwords", str(path), "--ignore-case"]
            text = "The Straße AND STRASSE"
            top = self.run_cli("top", "5", *flags, text=text)
            self.assertEqual(top.returncode, 0, top.stderr)
            self.assertEqual(top.stdout, "2 strasse\n")
            count = self.run_cli("count", *flags, text=text)
            self.assertEqual(count.returncode, 0, count.stderr)
            self.assertEqual(count.stdout, f"0 2 {len(text)}\n")

    def test_json(self):
        count = self.run_cli("--json", "count", text="x y x")
        self.assertEqual(count.returncode, 0, count.stderr)
        self.assertEqual(json.loads(count.stdout), {"lines": 0, "words": 3, "characters": 5})
        top = self.run_cli("top", "1", "--json", text="x y x")
        self.assertEqual(top.returncode, 0, top.stderr)
        self.assertEqual(json.loads(top.stdout), [{"word": "x", "count": 2}])

    def test_top_options_before_file(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "words.txt"
            path.write_text("A a b", encoding="utf-8")
            result = self.run_cli("top", "1", "--json", "--ignore-case", str(path))
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(json.loads(result.stdout), [{"word": "a", "count": 2}])
            self.assertNotEqual(self.run_cli("top", "1", "--unknown").returncode, 0)
            self.assertNotEqual(self.run_cli("top", "1", "-", "--json", str(path)).returncode, 0)

    def test_top_dash_prefixed_file(self):
        with tempfile.TemporaryDirectory() as folder:
            Path(folder, "-words").write_text("a a", encoding="utf-8")
            result = self.run_cli("top", "2", "--json", "--", "-words", cwd=folder)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(json.loads(result.stdout), [{"word": "a", "count": 2}])
