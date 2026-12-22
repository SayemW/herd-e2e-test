import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

import wordstat


class ShortestTests(unittest.TestCase):
    def test_shortest_word_uses_first_word_on_tie(self):
        self.assertEqual(wordstat.shortest_word("longer fig cat"), "fig")

    def test_shortest_word_empty_text(self):
        self.assertIsNone(wordstat.shortest_word(" \t\n"))

    def test_command_reads_file(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "words.txt"
            path.write_text("strawberry pear fig plum", encoding="utf-8")
            output = io.StringIO()
            with redirect_stdout(output):
                self.assertEqual(wordstat.main(["shortest", str(path)]), 0)
            self.assertEqual(output.getvalue(), "fig\n")

    def test_command_reads_stdin_and_emits_json(self):
        output = io.StringIO()
        with redirect_stdout(output), patch("sys.stdin", io.StringIO("longest a")):
            self.assertEqual(wordstat.main(["shortest", "--json"]), 0)
        self.assertEqual(output.getvalue(), '{"word": "a"}\n')

    def test_empty_input_prints_nothing(self):
        output = io.StringIO()
        with redirect_stdout(output), patch("sys.stdin", io.StringIO("")):
            self.assertEqual(wordstat.main(["shortest"]), 0)
        self.assertEqual(output.getvalue(), "")

    def test_empty_input_json_emits_null(self):
        output = io.StringIO()
        with redirect_stdout(output), patch("sys.stdin", io.StringIO("")):
            self.assertEqual(wordstat.main(["shortest", "--json"]), 0)
        self.assertEqual(output.getvalue(), '{"word": null}\n')


if __name__ == "__main__":
    unittest.main()
