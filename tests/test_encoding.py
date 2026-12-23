import io
import os
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

import wordstat


class EncodingTests(unittest.TestCase):
    def test_invalid_utf8(self):
        with tempfile.TemporaryDirectory() as directory:
            bad = Path(directory) / "invalid.txt"
            good = Path(directory) / "words.txt"
            good.write_text("hello", encoding="utf-8")
            for data in (b"\xff", b"\xef", b"\xef\xbb"):
                bad.write_bytes(data)
                for args in (["count", str(bad)],
                             ["top", "1", str(good), "--stopwords", str(bad)]):
                    with self.subTest(args=args, data=data):
                        stdout, stderr = io.StringIO(), io.StringIO()
                        with redirect_stdout(stdout), redirect_stderr(stderr):
                            status = wordstat.main(args)
                        self.assertEqual(status, 1)
                        self.assertEqual(stdout.getvalue(), "")
                        self.assertIn("wordstat:", stderr.getvalue())
                        self.assertIn("utf-8", stderr.getvalue())

    def test_leading_byte_order_mark_is_skipped(self):
        bom = b"\xef\xbb\xbf"
        data = bom + b"pear apple pear\n"
        with tempfile.TemporaryDirectory() as directory:
            words = Path(directory) / "words.txt"
            words.write_bytes(data)
            stopwords = Path(directory) / "stopwords.txt"
            stopwords.write_bytes(bom + b"pear\n")
            cases = (
                (["top", "2", str(words)], b"", [b"pear", b"2", b"apple", b"1"]),
                (["top", "2"], data, [b"pear", b"2", b"apple", b"1"]),
                (["top", "2", str(words), "--stopwords", str(stopwords)], b"", [b"apple", b"1"]),
                (["count", str(words)], b"", [b"1", b"3", b"16"]),
            )
            for args, stdin, expected in cases:
                with self.subTest(args=args):
                    result = subprocess.run([sys.executable, wordstat.__file__, *args],
                                            input=stdin, capture_output=True)
                    self.assertEqual((result.returncode, result.stdout.split(), result.stderr),
                                     (0, expected, b""))

    def test_leading_byte_order_mark_is_skipped_for_text_stdin(self):
        with tempfile.TemporaryDirectory() as directory:
            words = Path(directory) / "words.txt"
            words.write_text("pear apple pear\n", encoding="utf-8")
            cases = (
                (["top", "2"], "\ufeffpear apple pear\n", "pear 2\napple 1\n"),
                (["count"], "\ufeffpear apple pear\n", "1 3 16\n"),
                (["top", "2", str(words), "--stopwords", "-"], "\ufeffpear\n", "apple 1\n"),
                (["count"], "\ufeff\ufeffpear\n", "1 1 6\n"),
                (["top", "1"], "\ufeff\ufeffpear\n", "\ufeffpear 1\n"),
            )
            for args, text, expected in cases:
                with self.subTest(args=args, text=text):
                    stdout, stderr = io.StringIO(), io.StringIO()
                    with patch("sys.stdin", io.StringIO(text)), redirect_stdout(stdout), redirect_stderr(stderr):
                        status = wordstat.main(args)
                    self.assertEqual((status, stdout.getvalue(), stderr.getvalue()),
                                     (0, expected, ""))

    def test_stdin_is_utf8_whatever_its_encoding(self):
        script = Path(wordstat.__file__)
        env = dict(os.environ, PYTHONIOENCODING="latin-1")

        def count(data):
            return subprocess.run([sys.executable, str(script), "count"],
                                  input=data, env=env, capture_output=True)

        good = count("\u00e9\r\n".encode("utf-8"))
        self.assertEqual((good.returncode, good.stdout.split()), (0, [b"1", b"1", b"3"]))
        bad = count(b"\xff")
        self.assertEqual((bad.returncode, bad.stdout), (1, b""))
        self.assertIn(b"wordstat:", bad.stderr)

    def test_text_output_is_utf8_whatever_its_encoding(self):
        script = Path(wordstat.__file__)
        env = dict(os.environ, PYTHONIOENCODING="ascii")

        def run(args, data):
            return subprocess.run([sys.executable, str(script), *args],
                                  input=data, env=env, capture_output=True)

        e = "\u00e9".encode("utf-8")
        cases = (
            (["longest"], "a \u00e9\u00e9\n".encode("utf-8"), e * 2 + b"\n"),
            (["shortest"], "\u00e9 \u00e9\u00e9\n".encode("utf-8"), e + b"\n"),
            (["top", "2"], "\u00e9 a a\n".encode("utf-8"), b"a 2\n" + e + b" 1\n"),
        )
        for args, data, expected in cases:
            with self.subTest(args=args):
                result = run(args, data)
                self.assertEqual((result.returncode, result.stdout, result.stderr),
                                 (0, expected, b""))
