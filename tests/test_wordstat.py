import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "wordstat.py"


class WordstatTests(unittest.TestCase):
    def cli(self, *args, text="", code=0):
        result = subprocess.run(
            [sys.executable, "-X", "utf8", SCRIPT, *args],
            input=text, capture_output=True, encoding="utf-8",
        )
        self.assertEqual(result.returncode, code, result.stderr)
        return result.stdout

    def test_empty(self):
        self.assertEqual(self.cli("count"), "0 0 0\n")

    def test_unterminated_unicode(self):
        self.assertEqual(self.cli("count", "-", text="猫\nab"), "1 2 4\n")

    def test_ranking_and_limit(self):
        self.assertEqual(self.cli("top", "2", text="b z a z"), "z 2\na 1\n")

    def test_zero(self):
        self.assertEqual(self.cli("top", "0", text="a"), "")

    def test_negative(self):
        self.cli("top", "-1", code=2)

    def test_files_and_filters(self):
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "text"
            stop = Path(folder) / "stop"
            source.write_text("The Straße STRASSE", encoding="utf-8")
            stop.write_text("the\n", encoding="utf-8")
            args = [source, "--ignore-case", "--stopwords", stop, "--json"]
            self.assertEqual(json.loads(self.cli("count", *args)),
                             {"lines": 0, "words": 2, "characters": 18})
            self.assertEqual(json.loads(self.cli("top", "3", *args)),
                             [{"word": "strasse", "count": 2}])
            self.cli("count", Path(folder) / "missing", code=2)

    def test_option_before_stdin(self):
        output = self.cli("top", "1", "--json", "-", text="a a")
        self.assertEqual(json.loads(output), [{"word": "a", "count": 2}])

    def test_stopwords_respect_case_mode(self):
        with tempfile.TemporaryDirectory() as folder:
            stop = Path(folder) / "stop"
            stop.write_text("Straße\n", encoding="utf-8")
            args = ("top", "2", "--stopwords", stop)
            text = "Straße STRASSE"
            self.assertEqual(self.cli(*args, text=text), "STRASSE 1\n")
            self.assertEqual(self.cli(*args, "--ignore-case", text=text), "")

    def test_count_crlf_without_final_newline(self):
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "text"
            source.write_bytes("猫\r\nab".encode("utf-8"))
            self.assertEqual(self.cli("count", source), "1 2 5\n")
