import io
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

import wordstat


class TopTests(unittest.TestCase):
    def test_command_breaks_ties_before_cutoff(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "words.txt"
            path.write_text("pear apple\nplum\tplum pear apple plum", encoding="utf-8")
            output = io.StringIO()
            with redirect_stdout(output):
                self.assertEqual(wordstat.main(["top", "2", str(path)]), 0)
            self.assertEqual(output.getvalue(), "plum 3\napple 2\n")

    def test_large_limit_preserves_case(self):
        self.assertEqual(wordstat.top_words("a A", 5), [("A", 1), ("a", 1)])

    def test_empty_results(self):
        self.assertEqual(wordstat.top_words("  ", 3), [])
        self.assertEqual(wordstat.top_words("one", 0), [])

    def test_invalid_limit(self):
        for value in ("-1", "abc"):
            with self.subTest(value=value), redirect_stderr(io.StringIO()):
                with self.assertRaises(SystemExit) as error:
                    wordstat.main(["top", value, "unused"])
                self.assertEqual(error.exception.code, 2)

    def test_help_shows_one_n_and_one_optional_file(self):
        output = io.StringIO()
        with redirect_stdout(output), self.assertRaises(SystemExit) as error:
            wordstat.main(["top", "--help"])
        self.assertEqual(error.exception.code, 0)
        usage = " ".join(output.getvalue().split("\n\n")[0].split())
        self.assertTrue(usage.startswith("usage: wordstat top "), usage)
        self.assertTrue(usage.endswith(" N [FILE]"), usage)
        self.assertEqual(usage.count("[FILE]"), 1)
        for option in ("--ignore-case", "--stopwords PATH", "--json"):
            self.assertIn(f"[{option}]", usage)
