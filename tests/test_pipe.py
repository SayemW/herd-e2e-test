import os
import subprocess
import sys
import unittest

SCRIPT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "wordstat.py")


class BrokenPipeTests(unittest.TestCase):
    def test_closed_stdout_is_quiet(self):
        # Large output fails during print, small output only at the final flush.
        for words in (1, 20000):
            with self.subTest(words=words):
                read_end, write_end = os.pipe()
                os.close(read_end)
                try:
                    result = subprocess.run(
                        [sys.executable, SCRIPT, "top", str(words)],
                        input=" ".join(map(str, range(words))).encode(),
                        stdout=write_end, stderr=subprocess.PIPE)
                finally:
                    os.close(write_end)
                self.assertEqual((result.returncode, result.stderr), (1, b""))

    def test_closed_stdout_is_quiet_for_help(self):
        for unbuffered in ("", "1"):  # an empty value means buffered
            with self.subTest(unbuffered=unbuffered):
                read_end, write_end = os.pipe()
                os.close(read_end)
                try:
                    result = subprocess.run(
                        [sys.executable, SCRIPT, "--help"], stdout=write_end, stderr=subprocess.PIPE,
                        env={**os.environ, "PYTHONUNBUFFERED": unbuffered})
                finally:
                    os.close(write_end)
                self.assertEqual((result.returncode, result.stderr), (1, b""))


if __name__ == "__main__":
    unittest.main()
