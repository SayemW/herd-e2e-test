import io
import json
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

import wordstat


class JsonTests(unittest.TestCase):
    def run_json(self, argv, text):
        output = io.StringIO()
        with patch("sys.stdin", io.StringIO(text)), redirect_stdout(output):
            self.assertEqual(wordstat.main(argv), 0)
        return json.loads(output.getvalue())

    def test_count(self):
        self.assertEqual(self.run_json(["--json", "count"], "a b\n"),
                         {"lines": 1, "words": 2, "chars": 4})

    def test_top_preserves_order_and_escaping(self):
        self.assertEqual(self.run_json(["top", "2", "-", "--json"], 'é "a" é'),
                         [{"word": "é", "count": 2}, {"word": '"a"', "count": 1}])

    def test_empty_top(self):
        self.assertEqual(self.run_json(["top", "--json", "2"], ""), [])
