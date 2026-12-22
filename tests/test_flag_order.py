import contextlib
import io
import os
import tempfile
import unittest
from unittest.mock import patch

import wordstat


def run(*argv):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = wordstat.main(list(argv))
    return code, out.getvalue()


class FlagOrderTest(unittest.TestCase):
    def setUp(self):
        handle = tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8")
        handle.write("a b A\nb\n")
        handle.close()
        self.path = handle.name
        self.addCleanup(os.unlink, self.path)

    def test_option_between_n_and_file(self):
        self.assertEqual(run("top", "2", "--ignore-case", self.path), (0, "a 2\nb 2\n"))

    def test_option_before_n_and_after_file(self):
        expected = (0, "a 2\nb 2\n")
        self.assertEqual(run("top", "--ignore-case", "2", self.path), expected)
        self.assertEqual(run("top", "2", self.path, "--ignore-case"), expected)

    def test_json_after_subcommand(self):
        self.assertEqual(run("count", "--json", self.path)[1], run("--json", "count", self.path)[1])
        self.assertEqual(run("top", "1", "--json", self.path)[1], '[{"word": "b", "count": 2}]\n')

    def test_dash_filename_after_separator(self):
        for flag in ("--json", "--ignore-case"):
            with self.subTest(flag=flag), patch.object(wordstat, "read_file", return_value="a") as read:
                self.assertEqual(run("top", "1", flag, "--", "-input")[0], 0)
                read.assert_called_once_with("-input")

    def test_bad_operands(self):
        for argv in (["top", "x", self.path], ["top", "1", self.path, "extra"], ["top"]):
            with self.assertRaises(SystemExit) as ctx, contextlib.redirect_stderr(io.StringIO()):
                wordstat.main(argv)
            self.assertEqual(ctx.exception.code, 2)


if __name__ == "__main__":
    unittest.main()
