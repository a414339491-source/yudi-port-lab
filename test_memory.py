"""Exercise the real CLI with synthetic inputs only."""
import pathlib
import subprocess
import sys
import tempfile
import unittest

CLI = pathlib.Path(__file__).resolve().parent / "check_memory.py"
VALID = '{"base":1048576,"size":2097152}'
DEEPLY_NESTED = "[" * 2000 + "0" + "]" * 2000

class MemoryCheck(unittest.TestCase):
    def run_check(self, input_text, *, optimized=False, write_actual=True,
                  python_scanner=False):
        with tempfile.TemporaryDirectory() as d:
            root = pathlib.Path(d)
            actual, expected = root / "actual.json", root / "expected.json"
            if write_actual:
                actual.write_text(input_text, encoding="utf-8")
            expected.write_text(VALID, encoding="utf-8")
            args = [sys.executable] + (["-O"] if optimized else [])
            if python_scanner:
                # The C scanner can parse deeply nested JSON on some versions.
                # Select the standard-library Python scanner for this exception test.
                args += ["-c", "import json.scanner, runpy, sys; "
                         "json.scanner.make_scanner = json.scanner.py_make_scanner; "
                         "sys.argv = sys.argv[1:]; "
                         "runpy.run_path(sys.argv[0], run_name='__main__')"]
            return subprocess.run([*args, str(CLI), str(actual), str(expected)],
                                  capture_output=True, text=True, timeout=5)

    def test_equal(self):
        got = self.run_check(VALID)
        self.assertEqual(got.returncode, 0)
        self.assertIn("MATCH:", got.stdout)

    def test_mismatch_in_normal_and_optimized_python(self):
        for optimized in (False, True):
            with self.subTest(optimized=optimized):
                self.assertEqual(self.run_check('{"base":1048576,"size":4096}',
                                                optimized=optimized).returncode, 1)

    def test_reject_invalid_inputs(self):
        for bad in ('{"base":2}', '{"base":true,"size":2}', '{"base":2,"base":3,"size":1}',
                    '{"base":18446744073709551615,"size":2}', '{"base":0,"size":0}',
                    '{"base":-1,"size":1}', '{', ' ' * 5000 + VALID, DEEPLY_NESTED):
            with self.subTest(bad=bad[:60]):
                got = self.run_check(bad, python_scanner=(bad == DEEPLY_NESTED))
                self.assertEqual(got.returncode, 2)
                self.assertTrue(got.stderr.startswith("Invalid input:"), got.stderr)
                if bad == DEEPLY_NESTED:
                    self.assertIn("recursion", got.stderr.lower())

    def test_missing_file(self):
        got = self.run_check("", write_actual=False)
        self.assertEqual(got.returncode, 2)
        self.assertTrue(got.stderr.startswith("Invalid input:"), got.stderr)

if __name__ == "__main__":
    unittest.main()
