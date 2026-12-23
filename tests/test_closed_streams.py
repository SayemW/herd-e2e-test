import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "wordstat.py"


def run_without(stream, *args):
    """Run wordstat from a shell that closes one stream first, like `count <&-`."""
    return subprocess.run(
        ["sh", "-c", f'exec "$@" {stream}', "sh", sys.executable, str(SCRIPT), *args],
        input=b"", stdout=subprocess.PIPE, stderr=subprocess.PIPE)


class ClosedStreamTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = str(Path(directory.name) / "words.txt")
        Path(self.path).write_text("pear apple pear\n", encoding="utf-8")

    def test_closed_stdin_is_reported(self):
        for args in (["count"], ["top", "1", "-"], ["top", "1", self.path, "--stopwords", "-"]):
            with self.subTest(args=args):
                result = run_without("<&-", *args)
                self.assertEqual((result.returncode, result.stdout, result.stderr),
                                 (1, b"", b"wordstat: standard input is closed\n"))

    def test_closed_stdin_does_not_matter_for_a_named_file(self):
        result = run_without("<&-", "count", self.path)
        self.assertEqual((result.returncode, result.stdout, result.stderr), (0, b"1 3 16\n", b""))

    def test_closed_stdout_is_reported(self):
        for args in (["count", self.path], ["--help"]):
            with self.subTest(args=args):
                result = run_without(">&-", *args)
                self.assertEqual((result.returncode, result.stderr),
                                 (1, b"wordstat: standard output is closed\n"))


if __name__ == "__main__":
    unittest.main()
