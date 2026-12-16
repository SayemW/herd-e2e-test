"""Tests for wordstat.py. Run from the repository root: python3 -m unittest"""

import contextlib
import importlib.util
import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

SCRIPT = Path(__file__).resolve().parent.parent / "wordstat.py"
_spec = importlib.util.spec_from_file_location("wordstat", SCRIPT)
wordstat = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(wordstat)

# One CRLF line ending, a non-ASCII word and no final newline: wc -lwm gives 1 3 10.
CRLF_TEXT = "猫\r\none two".encode()
SAMPLE = "The cat and THE dog\nthe Straße STRASSE a\n"


def run(*args, stdin=b"", cwd=None):
    """Run wordstat.py in UTF-8 mode and return the finished process, with bytes output."""
    return subprocess.run(
        [sys.executable, "-X", "utf8", str(SCRIPT), *map(str, args)],
        input=stdin, capture_output=True, cwd=cwd, timeout=30,
    )


class FunctionTests(unittest.TestCase):
    def test_count(self):
        self.assertEqual(wordstat.count(""), (0, 0, 0))
        self.assertEqual(wordstat.count(CRLF_TEXT.decode()), (1, 3, 10))
        self.assertEqual(wordstat.count("a\tb\n\n  c\n"), (3, 3, 9))

    def test_count_filters_only_words(self):
        text = SAMPLE
        self.assertEqual(wordstat.count(text), (2, 9, 41))
        self.assertEqual(wordstat.count(text, ignore_case=True, stopwords={"the", "a"}), (2, 5, 41))

    def test_top_orders_by_count_then_word(self):
        text = "b a c b c b d"
        self.assertEqual(wordstat.top(text, 3), [("b", 3), ("c", 2), ("a", 1)])
        self.assertEqual(wordstat.top(text, 0), [])
        self.assertEqual(len(wordstat.top(text, 100)), 4)

    def test_ignore_case_uses_casefold(self):
        self.assertEqual(wordstat.words("Straße STRASSE The the", ignore_case=True),
                         ["strasse", "strasse", "the", "the"])
        self.assertEqual(wordstat.words("The the"), ["The", "the"])

    def test_stopwords_match_case_unless_ignore_case(self):
        self.assertEqual(wordstat.words("The the a", stopwords={"the"}), ["The", "a"])
        self.assertEqual(wordstat.words("The the a", ignore_case=True, stopwords={"the"}), ["a"])

    def test_read_stopwords(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "stop.txt"
            path.write_bytes(b"The\r\n\r\nA\r\n")
            self.assertEqual(wordstat.read_stopwords(path), {"The", "A"})
            self.assertEqual(wordstat.read_stopwords(path, ignore_case=True), {"the", "a"})


class CliTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        self.path = self.dir / "input.txt"
        self.path.write_bytes(SAMPLE.encode())
        self.stopwords = self.dir / "stop.txt"
        self.stopwords.write_text("the\nA\n", encoding="utf-8")

    def ok(self, *args, stdin=b""):
        result = run(*args, stdin=stdin)
        self.assertEqual(result.returncode, 0, result.stderr.decode())
        self.assertEqual(result.stderr, b"")
        return result.stdout.decode()

    def fails(self, *args, stdin=b"", code=2):
        result = run(*args, stdin=stdin)
        self.assertEqual(result.returncode, code)
        self.assertNotIn(b"Traceback", result.stderr)
        return result.stderr.decode()

    def test_count_file(self):
        self.path.write_bytes(CRLF_TEXT)
        self.assertEqual(self.ok("count", self.path), f"1 3 10 {self.path}\n")

    def test_top_file(self):
        self.assertEqual(self.ok("top", 2, self.path), "1 STRASSE\n1 Straße\n")

    def test_stdin_keeps_bytes_and_prints_no_name(self):
        for source in ([], ["-"]):
            with self.subTest(source=source):
                self.assertEqual(self.ok("count", *source, stdin=CRLF_TEXT), "1 3 10\n")
                self.assertEqual(self.ok("top", 1, *source, stdin=b"b a b\n"), "2 b\n")

    def test_file_is_read_instead_of_stdin(self):
        self.assertEqual(self.ok("count", self.path, stdin=b"\xff"), f"2 9 41 {self.path}\n")

    def test_invalid_utf8_exits_2(self):
        self.path.write_bytes(b"ok \xff\n")
        self.assertIn(str(self.path), self.fails("count", self.path, stdin=b"ok\n"))
        for source in ([], ["-"]):
            with self.subTest(source=source):
                self.assertIn("standard input", self.fails("count", *source, stdin=b"\xff"))

    def test_filters(self):
        self.assertEqual(self.ok("count", "--ignore-case", self.path), f"2 9 41 {self.path}\n")
        self.assertEqual(self.ok("count", "--stopwords", self.stopwords, self.path), f"2 8 41 {self.path}\n")
        self.assertEqual(
            self.ok("count", "--ignore-case", "--stopwords", self.stopwords, self.path),
            f"2 5 41 {self.path}\n",
        )
        self.assertEqual(
            self.ok("top", 2, "--ignore-case", "--stopwords", self.stopwords, "-", stdin=SAMPLE.encode()),
            "2 strasse\n1 and\n",
        )

    def test_options_anywhere(self):
        expected = "3 the\n2 strasse\n1 a\n"
        for args in (
            ["top", 3, "--ignore-case", self.path],
            ["top", 3, self.path, "--ignore-case"],
            ["top", "--ignore-case", 3, self.path],
        ):
            with self.subTest(args=args):
                self.assertEqual(self.ok(*args), expected)

    def test_everything_filtered(self):
        self.path.write_text("The the\n", encoding="utf-8")
        args = ["--ignore-case", "--stopwords", self.stopwords, self.path]
        self.assertEqual(self.ok("top", 5, *args), "")
        self.assertEqual(self.ok("count", *args), f"1 0 8 {self.path}\n")

    def test_bad_arguments_exit_2(self):
        missing = self.dir / "missing.txt"
        for args in (
            ["count", missing],
            ["count", self.path, self.path],
            ["top", 2, "--ignore-case", self.path, self.path],
            ["count", "--bogus", self.path],
            ["count", "--stopwords", missing, self.path],
            ["top", -1, self.path],
            ["top", "x", self.path],
        ):
            with self.subTest(args=args):
                self.fails(*args)

    def json_ok(self, *args, stdin=b""):
        out = self.ok(*args, stdin=stdin)
        self.assertEqual(out.count("\n"), 1, out)
        return json.loads(out)

    def test_count_json(self):
        self.path.write_bytes(CRLF_TEXT)
        self.assertEqual(
            self.json_ok("count", "--json", self.path),
            {"lines": 1, "words": 3, "characters": 10, "file": str(self.path)},
        )
        for source in ([], ["-"]):
            with self.subTest(source=source):
                self.assertEqual(
                    self.json_ok("count", "--json", *source, stdin=CRLF_TEXT),
                    {"lines": 1, "words": 3, "characters": 10, "file": None},
                )

    def test_top_json(self):
        self.assertEqual(
            self.json_ok("top", 2, "--json", "--ignore-case", self.path),
            [{"word": "the", "count": 3}, {"word": "strasse", "count": 2}],
        )
        self.assertEqual(self.json_ok("top", 0, "--json", self.path), [])
        self.path.write_text("The the\n", encoding="utf-8")
        self.assertEqual(
            self.json_ok("top", 5, "--json", "--ignore-case", "--stopwords", self.stopwords, self.path), []
        )

    def test_json_keeps_non_ascii(self):
        path = self.dir / "猫.txt"
        path.write_bytes(CRLF_TEXT)
        self.assertIn(f'"file": "{path}"', self.ok("count", "--json", path))
        out = self.ok("top", 3, "--json", stdin=CRLF_TEXT)
        self.assertIn("猫", out)
        self.assertEqual(
            json.loads(out),
            [{"word": "one", "count": 1}, {"word": "two", "count": 1}, {"word": "猫", "count": 1}],
        )

    def test_closed_stdin_exits_2(self):
        # With fd 0 closed, Python sets sys.stdin to None.
        for args in (["count"], ["top", "2", "-"]):
            with self.subTest(args=args):
                stderr = io.StringIO()
                with mock.patch.object(wordstat.sys, "stdin", None), \
                        contextlib.redirect_stderr(stderr), \
                        self.assertRaises(SystemExit) as caught:
                    wordstat.main(args)
                self.assertEqual(caught.exception.code, 2)
                self.assertIn("standard input: closed", stderr.getvalue())

    def test_no_command_prints_help(self):
        result = run()
        self.assertEqual(result.returncode, 1)
        self.assertIn(b"usage:", result.stdout)


if __name__ == "__main__":
    unittest.main()
