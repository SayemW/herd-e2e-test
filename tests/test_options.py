import io
import os
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from unittest.mock import patch

import wordstat


class OptionsTests(unittest.TestCase):
    def test_ignore_case(self):
        self.assertEqual(wordstat.top_words("A a b", 5, ignore_case=True), [("a", 2), ("b", 1)])

    def test_unicode_case_folding(self):
        ranked = wordstat.top_words("Straße STRASSE Fuß", 5, ignore_case=True, stopwords={"FUSS"})
        self.assertEqual(ranked, [("strasse", 2)])

    def test_case_sensitive_by_default(self):
        self.assertEqual(wordstat.top_words("A a", 5), [("A", 1), ("a", 1)])

    def test_stopwords(self):
        self.assertEqual(wordstat.top_words("the cat the dog", 5, stopwords={"the"}),
                         [("cat", 1), ("dog", 1)])

    def test_stopwords_fold_with_ignore_case(self):
        self.assertEqual(wordstat.top_words("The cat", 5, ignore_case=True, stopwords={"THE"}),
                         [("cat", 1)])

    def test_cli(self):
        with tempfile.NamedTemporaryFile("w", delete=False, encoding="utf-8") as f:
            f.write("the\nof\n")
        try:
            out = io.StringIO()
            with patch("sys.stdin", io.StringIO("The cat of the Cat")), redirect_stdout(out):
                code = wordstat.main(["top", "3", "--ignore-case", "--stopwords", f.name])
            self.assertEqual((code, out.getvalue()), (0, "cat 2\n"))
        finally:
            os.unlink(f.name)

    def test_missing_stopwords_file(self):
        with patch("sys.stdin", io.StringIO("a")):
            self.assertEqual(wordstat.main(["top", "1", "-", "--stopwords", "/nonexistent"]), 1)

    def test_missing_file_is_reported_before_reading_stdin(self):
        for argv in (["top", "1", "--stopwords", "/nonexistent"],
                     ["top", "1", "/nonexistent", "--stopwords", "-"]):
            with self.subTest(argv=argv):
                source = io.StringIO("a")
                err = io.StringIO()
                with patch("sys.stdin", source), redirect_stderr(err):
                    self.assertEqual(wordstat.main(argv), 1)
                self.assertIn("/nonexistent", err.getvalue())
                self.assertEqual(source.tell(), 0)

    def test_empty_stopwords_path(self):
        with patch("sys.stdin", io.StringIO("a")), patch("sys.stderr", io.StringIO()) as err:
            with redirect_stdout(io.StringIO()) as out:
                code = wordstat.main(["top", "1", "--stopwords", ""])
        self.assertEqual(code, 1)
        self.assertEqual(out.getvalue(), "")
        self.assertIn("wordstat:", err.getvalue())

    def test_conflicting_stdin_sources(self):
        for files in ([], ["-"]):
            with self.subTest(files=files):
                source = io.StringIO("the cat")
                err = io.StringIO()
                with patch("sys.stdin", source), redirect_stderr(err):
                    with self.assertRaises(SystemExit) as exc:
                        wordstat.main(["top", "2", *files, "--stopwords", "-"])
                self.assertEqual(exc.exception.code, 2)
                self.assertIn("FILE and --stopwords cannot both read from stdin", err.getvalue())
                self.assertEqual(source.tell(), 0)

    def test_stopwords_from_stdin_with_input_file(self):
        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "input.txt")
            with open(path, "w", encoding="utf-8") as handle:
                handle.write("the cat")
            out = io.StringIO()
            with patch("sys.stdin", io.StringIO("the\n")), redirect_stdout(out):
                code = wordstat.main(["top", "2", path, "--stopwords", "-"])
            self.assertEqual((code, out.getvalue()), (0, "cat 1\n"))
