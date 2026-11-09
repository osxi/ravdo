"""The test runner gives every module a private TMPDIR, fails on leftovers and removes the lot."""

import contextlib
import io
import os
import tempfile
import unittest
from pathlib import Path

import run
import support

CLEAN = """import unittest
class T(unittest.TestCase):
    def test_ok(self):
        self.assertTrue(True)
"""

LEAKY = """import os, tempfile, unittest
class T(unittest.TestCase):
    def test_leaks(self):
        tempfile.mkdtemp(prefix="seeded-leak-")
        print("TMPDIR=" + os.environ["TMPDIR"])
"""

XCRUN = """import os, unittest
class T(unittest.TestCase):
    def test_cache(self):
        with open(os.path.join(os.environ["TMPDIR"], "xcrun_db"), "wb") as f:
            f.write(b"XR1L" + bytes(8))
"""

FAKE_XCRUN = """import os, unittest
class T(unittest.TestCase):
    def test_cache(self):
        with open(os.path.join(os.environ["TMPDIR"], "xcrun_db"), "w") as f:
            f.write("test-owned file that only borrows the name")
"""

XCRUN_AND_LEAK = (
    LEAKY
    + """        with open(os.path.join(os.environ["TMPDIR"], "xcrun_db"), "wb") as f:
            f.write(b"XR1L")
"""
)

WHERE = """import os, unittest
class T(unittest.TestCase):
    def test_where(self):
        print("TMPDIR=" + os.environ["TMPDIR"])
        self.fail("show output")
"""


class RunnerTempGuardTest(unittest.TestCase):
    def setUp(self):
        self.tmp = support.mkdtemp()

    def make(self, **modules):
        for name, text in modules.items():
            (self.tmp / f"{name}.py").write_text(text)

    def go(self, *names):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            rc = run.main(list(names), directory=self.tmp)
        return rc, out.getvalue()

    def test_clean_module_passes(self):
        self.make(test_clean=CLEAN)
        rc, out = self.go("test_clean")
        self.assertEqual(rc, 0, out)

    def test_plugin_suite_passes_with_a_symlinked_temp_root(self):
        target = self.tmp / "target"
        target.mkdir()
        alias = self.tmp / "alias"
        try:
            alias.symlink_to(target, target_is_directory=True)
        except (OSError, NotImplementedError) as err:
            self.skipTest(f"directory symlinks unavailable: {err}")
        _, rc, out, _ = run.run_module("test_dispatch", dict(os.environ), alias, run.HERE)
        self.assertEqual(rc, 0, out)

    def test_seeded_leak_fails_and_names_the_entry(self):
        self.make(test_leaky=LEAKY, test_clean=CLEAN)
        rc, out = self.go("test_leaky", "test_clean")
        self.assertEqual(rc, 1)
        self.assertIn("test_leaky", out)
        self.assertIn("leaked temp entries", out)
        self.assertIn("seeded-leak-", out)
        self.assertIn("FAILED: test_leaky", out)

    def test_apple_xcrun_cache_is_not_a_leak(self):
        self.make(test_cache=XCRUN)
        rc, out = self.go("test_cache")
        self.assertEqual(rc, 0, out)
        self.assertNotIn("xcrun_db", out)

    def test_a_test_owned_file_named_xcrun_db_is_still_a_leak(self):
        self.make(test_fake=FAKE_XCRUN)
        rc, out = self.go("test_fake")
        self.assertEqual(rc, 1)
        self.assertIn("xcrun_db", out)

    def test_seeded_leak_is_named_next_to_an_xcrun_cache(self):
        self.make(test_both=XCRUN_AND_LEAK)
        rc, out = self.go("test_both")
        self.assertEqual(rc, 1)
        self.assertIn("leaked temp entries (1): seeded-leak-", out)
        self.assertNotIn("xcrun_db", out)

    def test_each_module_gets_a_private_tmpdir_removed_afterward(self):
        self.make(test_where=WHERE)
        _, out = self.go("test_where")
        shown = [ln.split("=", 1)[1] for ln in out.splitlines() if ln.startswith("TMPDIR=")]
        self.assertEqual(len(shown), 1, out)
        self.assertNotEqual(Path(shown[0]).parent, Path(tempfile.gettempdir()))
        self.assertFalse(Path(shown[0]).exists())
        self.assertFalse(Path(shown[0]).parent.exists())

    def test_the_leaked_tree_is_removed_too(self):
        self.make(test_leaky=LEAKY)
        _, out = self.go("test_leaky")
        shown = [ln.split("=", 1)[1] for ln in out.splitlines() if ln.startswith("TMPDIR=")]
        self.assertFalse(Path(shown[0]).parent.exists())

    def test_running_twice_leaves_the_temp_entry_count_unchanged(self):
        self.make(test_leaky=LEAKY, test_clean=CLEAN)
        before = sorted(os.listdir(tempfile.gettempdir()))
        self.go("test_leaky", "test_clean")
        self.go("test_leaky", "test_clean")
        self.assertEqual(sorted(os.listdir(tempfile.gettempdir())), before)


if __name__ == "__main__":
    unittest.main()
