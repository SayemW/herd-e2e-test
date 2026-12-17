import io
import unittest
from contextlib import redirect_stderr, redirect_stdout

import wordstat


class SkeletonTests(unittest.TestCase):
    def test_no_command_prints_help_and_fails(self):
        out = io.StringIO()
        with redirect_stdout(out):
            self.assertEqual(wordstat.main([]), 1)
        self.assertIn("usage: wordstat", out.getvalue())

    def test_unknown_command_exits_with_usage_error(self):
        with redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit) as error:
                wordstat.main(["bogus"])
        self.assertEqual(error.exception.code, 2)
