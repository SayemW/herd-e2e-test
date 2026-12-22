import io
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

import wordstat


class StdinTests(unittest.TestCase):
    def test_implicit_and_explicit_stdin(self):
        for command, expected in [(["count"], "1 3 6\n"), (["top", "1"], "a 2\n")]:
            for filename in ([], ["-"]):
                argv = command + filename
                output = io.StringIO()
                with self.subTest(argv=argv), redirect_stdout(output):
                    with patch("sys.stdin", io.StringIO("b a a\n")) as stream:
                        self.assertEqual(wordstat.main(argv), 0)
                        self.assertFalse(stream.closed)
                    self.assertEqual(output.getvalue(), expected)
