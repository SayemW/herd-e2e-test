import io
import json
import os
import sys
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import wordstat


def run(argv, text):
    with patch("sys.stdin", io.StringIO(text)), redirect_stdout(io.StringIO()) as out:
        code = wordstat.main(argv)
    return code, out.getvalue()


class TimeTests(unittest.TestCase):
    def test_rounds_up_to_whole_minutes(self):
        for words, minutes in ((0, 0), (1, 1), (200, 1), (201, 2), (400, 2)):
            with self.subTest(words=words):
                self.assertEqual(run(["time"], "word " * words), (0, f"{minutes}\n"))

    def test_json(self):
        code, out = run(["time", "-", "--json"], "word " * 201)
        self.assertEqual((code, json.loads(out)), (0, {"minutes": 2}))


if __name__ == "__main__":
    unittest.main()
