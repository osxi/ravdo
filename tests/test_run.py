"""The test runner gives every module a private TMPDIR, fails on leftovers and removes the lot."""

import contextlib
import io
import json
import os
import tempfile
import unittest
from pathlib import Path

import cover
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

PLUGIN_SEES_ROOT = """import os, subprocess, unittest
import support
class T(unittest.TestCase):
    def test_root(self):
        root = support.mkdtemp()
        (root / "ravdo.toml").touch()
        plugin = root / ".ravdo-plugins/ravdo-where"
        plugin.parent.mkdir()
        plugin.write_text('#!/bin/sh\\necho "$RAVDO_ROOT"\\npwd -P\\n')
        plugin.chmod(0o755)
        env = {k: v for k, v in os.environ.items() if not k.startswith("RAVDO_")}
        done = subprocess.run(
            [str(support.REPO / "framework/ravdo"), "where"],
            cwd=root, env={**env, **support.SHARE_OFF}, capture_output=True, text=True,
        )
        self.assertEqual(done.stdout.splitlines(), [str(root)] * 2, done.stderr)
"""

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

    @support.slow
    def test_a_plugin_test_passes_with_a_symlinked_temp_root(self):
        self.make(test_plugin=PLUGIN_SEES_ROOT)
        target = self.tmp / "target"
        target.mkdir()
        alias = self.tmp / "alias"
        try:
            alias.symlink_to(target, target_is_directory=True)
        except (OSError, NotImplementedError) as err:
            self.skipTest(f"directory symlinks unavailable: {err}")
        env = {**os.environ, "PYTHONPATH": str(run.HERE)}
        _, rc, out, *_ = run.run_module("test_plugin", env, alias, self.tmp)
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


class OrderTest(unittest.TestCase):
    """The longest modules start first, as they were last measured (tests/durations.json)."""

    def setUp(self):
        self.tmp = support.mkdtemp()
        for name, size in (("test_big", 900), ("test_mid", 500), ("test_small", 10)):
            (self.tmp / f"{name}.py").write_text("#" * size)

    def test_measured_time_decides_and_size_orders_the_rest(self):
        names = ["test_big", "test_mid", "test_small"]
        self.assertEqual(run.longest_first(names, self.tmp), names)  # nothing measured
        (self.tmp / run.TIMES).write_text(json.dumps({"test_small": 40.0, "test_big": 1.0}))
        # A new module has no time yet: it goes first, because it may be a long one.
        self.assertEqual(run.longest_first(names, self.tmp), ["test_mid", "test_small", "test_big"])

    def test_times_are_measured_and_kept_for_the_modules_that_did_not_run(self):
        (self.tmp / run.TIMES).write_text(json.dumps({"test_other": 3.0}))
        (self.tmp / "test_clean.py").write_text(CLEAN)
        (self.tmp / "test_other.py").write_text(CLEAN)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            rc = run.main(["--times", "test_clean"], directory=self.tmp)
        self.assertEqual(rc, 0, out.getvalue())
        self.assertRegex(out.getvalue(), r"test_clean +[\d.]+ s +[\d.]+ CPU s")
        self.assertRegex(out.getvalue(), r"1 modules \(fast, \d+ jobs\) in .*s, [\d.]+ CPU s: OK")
        kept = json.loads((self.tmp / run.TIMES).read_text())
        self.assertEqual((sorted(kept), kept["test_other"]), (["test_clean", "test_other"], 3.0))

    def test_every_tracked_time_is_of_a_module_that_exists(self):
        times = json.loads((run.HERE / run.TIMES).read_text())
        self.assertEqual([n for n in times if not (run.HERE / f"{n}.py").is_file()], [])


class CoverageTest(unittest.TestCase):
    def entry(self, lines, missing_lines, branches, missing_branches):
        return {
            "summary": {
                "num_statements": lines,
                "covered_lines": lines - missing_lines,
                "missing_lines": missing_lines,
                "num_branches": branches,
                "covered_branches": branches - missing_branches,
                "missing_branches": missing_branches,
            }
        }

    def report(self, **files):
        total = self.entry(100, 10, 10, 1)["summary"]
        return {"files": files, "totals": total}

    def test_a_module_with_a_lower_share_or_none_is_named(self):
        good = self.entry(10, 1, 4, 1)
        base = self.report(same=good, lines=good, branches=good, gone=good)
        now = self.report(
            same=self.entry(20, 2, 8, 2), lines=self.entry(10, 2, 4, 1),
            branches=self.entry(10, 1, 4, 2), new=self.entry(5, 5, 0, 0),
        )  # fmt: skip
        self.assertEqual(
            [line.split(":")[0] for line in cover.worse(base, now)], ["branches", "gone", "lines"]
        )

    def test_a_venv_without_coverage_is_refused_with_the_way_to_make_one(self):
        with contextlib.redirect_stderr(io.StringIO()) as err:
            self.assertEqual(run.main(["--full", "--coverage", str(support.mkdtemp())]), 2)
        self.assertIn("CONTRIBUTING.md", err.getvalue())


if __name__ == "__main__":
    unittest.main()
