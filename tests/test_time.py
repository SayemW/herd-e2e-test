import io
import json
import os
import sys
import tempfile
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

    def test_time_reads_named_file_instead_of_stdin(self):
        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "reading sample.txt")
            with open(path, "w", encoding="utf-8") as sample:
                sample.write("猫\tpear\n" * 200 + "apple")
            self.assertEqual(run(["time", path], "one"), (0, "3\n"))

    def test_json(self):
        code, out = run(["time", "-", "--json"], "word " * 201)
        self.assertEqual((code, json.loads(out)), (0, {"minutes": 2}))


if __name__ == "__main__":
    unittest.main()
