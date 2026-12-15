import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "wordstat.py"


class WordstatTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "example file"

    def cli(self, *args, text="", code=0, cwd=None):
        result = subprocess.run(
            [sys.executable, "-X", "utf8", SCRIPT, *args],
            input=text, capture_output=True, encoding="utf-8", cwd=cwd,
        )
        self.assertEqual(result.returncode, code, result.stderr)
        if code:
            self.assertNotIn("Traceback", result.stderr)
            self.assertTrue(result.stderr)
            self.assertFalse(result.stdout)
        return result.stdout

    def test_count_unicode_crlf(self):
        data = "猫\r\none two".encode()
        self.path.write_bytes(data)
        self.assertEqual(self.cli("count", self.path), f"1 3 10 {self.path}\n")
        for source in ([], ["-"]):
            with self.subTest(source=source):
                result = subprocess.run(
                    [sys.executable, "-X", "utf8", SCRIPT, "count", *source],
                    input=data, capture_output=True, check=True,
                )
                self.assertEqual(result.stdout.splitlines(), [b"1 3 10"])

    def test_stdin(self):
        for args in ([], ["-"]):
            self.assertEqual(self.cli("count", *args), "0 0 0\n")
            self.assertEqual(self.cli("top", "1", *args, text="a a b"), "a 2\n")

    def test_tie_at_cutoff(self):
        self.assertEqual(self.cli("top", "2", text="c b a c"), "c 2\na 1\n")

    def test_limits(self):
        self.assertEqual(self.cli("top", "0", text="a"), "")
        self.assertEqual(self.cli("top", "10", text="a"), "a 1\n")

    def test_filters(self):
        self.path.write_text("THE\nand\n", encoding="utf-8")
        flags = ["--ignore-case", "--stopwords", self.path]
        text = "the Straße AND STRASSE"
        self.assertEqual(self.cli("top", "3", *flags, text=text), "strasse 2\n")
        self.assertEqual(self.cli("count", *flags, text=text), f"0 2 {len(text)}\n")

    def test_json(self):
        result = self.cli("count", "--json", text="z\n")
        self.assertEqual(json.loads(result), {"lines": 1, "words": 1, "characters": 2})
        result = self.cli("top", "1", "--json", text="z z")
        self.assertEqual(json.loads(result), [{"word": "z", "count": 2}])

    def test_invalid_utf8(self):
        data = b"\xff\n"
        self.path.write_bytes(data)
        for command in (["count"], ["top", "1"]):
            for source in ([], ["-"], [self.path]):
                # Valid stdin for the file case, so reading the wrong source would pass.
                stdin = b"ok\n" if source == [self.path] else data
                with self.subTest(command=command, source=source):
                    result = subprocess.run(
                        [sys.executable, "-X", "utf8", SCRIPT, *command, *source],
                        input=stdin, capture_output=True,
                    )
                    self.assertEqual(result.returncode, 2)
                    self.assertEqual(result.stdout, b"")
                    self.assertIn(b"utf-8", result.stderr)
                    self.assertNotIn(b"Traceback", result.stderr)

    def test_valid_file_ignores_invalid_stdin(self):
        self.path.write_bytes(b"ok\n")
        result = subprocess.run(
            [sys.executable, "-X", "utf8", SCRIPT, "count", self.path],
            input=b"\xff\n", capture_output=True, check=True,
        )
        self.assertEqual(result.stdout, f"1 1 3 {self.path}\n".encode())

    def test_errors(self):
        self.cli("count", self.path, code=2)
        self.cli("top", "-1", code=2)
        self.cli("top", "abc", code=2)
        self.cli("count", "--stopwords", self.path, code=2)

    def test_options_before_file(self):
        self.path.write_text("B a b\n", encoding="utf-8")
        self.assertEqual(self.cli("top", "2", "--ignore-case", self.path), "b 2\na 1\n")
        self.assertEqual(self.cli("top", "1", "--json", "-", text="c"),
                         '[{"word": "c", "count": 1}]\n')
        result = self.cli("count", "--json", self.path)
        self.assertEqual(json.loads(result), {"lines": 1, "words": 3, "characters": 6})
        self.cli("top", "1", "--json", self.path, self.path, code=2)
        self.cli("count", "--json", self.path, self.path, code=2)

    def test_double_dash_after_options(self):
        self.path.write_text("b a b\n", encoding="utf-8")
        result = self.cli("top", "2", "--json", "--", self.path)
        self.assertEqual(json.loads(result), [{"word": "b", "count": 2}, {"word": "a", "count": 1}])
        result = self.cli("count", "--json", "--", self.path)
        self.assertEqual(json.loads(result), {"lines": 1, "words": 3, "characters": 6})
        dashed = self.path.with_name("-dash.txt")
        dashed.write_text("x\n", encoding="utf-8")
        self.assertEqual(
            self.cli("top", "1", "--json", "--", "-dash.txt", cwd=self.path.parent),
            '[{"word": "x", "count": 1}]\n',
        )
        self.assertEqual(self.cli("top", "1", "--json", "--", text="y"), '[{"word": "y", "count": 1}]\n')
        self.cli("top", "1", "--json", "--", self.path, self.path, code=2)
        self.cli("top", "1", "--bogus", "--", self.path, code=2)

    def test_reader_stops_early(self):
        self.path.write_text(" ".join(f"w{i}" for i in range(50000)), encoding="utf-8")
        process = subprocess.Popen(
            [sys.executable, "-X", "utf8", SCRIPT, "top", "50000", self.path],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        )
        self.assertEqual(process.stdout.readline(), b"w0 1\n")
        process.stdout.close()
        errors = process.stderr.read()
        process.stderr.close()
        self.assertEqual(process.wait(), 1)
        self.assertEqual(errors, b"")
