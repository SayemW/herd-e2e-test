import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

import wordstat


class LongestTests(unittest.TestCase):
    def test_longest_word_uses_first_word_on_tie(self):
        self.assertEqual(wordstat.longest_word("first later"), "first")

    def test_longest_word_empty_text(self):
        self.assertIsNone(wordstat.longest_word(" \t\n"))

    def test_command_reads_file(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "words.txt"
            path.write_text("small longest word", encoding="utf-8")
            output = io.StringIO()
            with redirect_stdout(output):
                self.assertEqual(wordstat.main(["longest", str(path)]), 0)
            self.assertEqual(output.getvalue(), "longest\n")

    def test_command_reads_stdin_and_emits_json(self):
        output = io.StringIO()
        with redirect_stdout(output), patch("sys.stdin", io.StringIO("a longest")):
            self.assertEqual(wordstat.main(["longest", "--json"]), 0)
        self.assertEqual(output.getvalue(), '{"word": "longest"}\n')

    def test_empty_input_prints_nothing(self):
        output = io.StringIO()
        with redirect_stdout(output), patch("sys.stdin", io.StringIO("")):
            self.assertEqual(wordstat.main(["longest"]), 0)
        self.assertEqual(output.getvalue(), "")

    def test_empty_input_json_emits_null(self):
        output = io.StringIO()
        with redirect_stdout(output), patch("sys.stdin", io.StringIO("")):
            self.assertEqual(wordstat.main(["longest", "--json"]), 0)
        self.assertEqual(output.getvalue(), '{"word": null}\n')


if __name__ == "__main__":
    unittest.main()
