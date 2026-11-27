"""RV-206: preset test, lint and run leave a committed lockfile unchanged, even a stale one."""

import shutil
import unittest

from test_preset_setup import SetupCase

STALE = b"# synthetic stale lockfile\n"
# Stands in for cargo with a stale Cargo.lock: --locked fails, anything else rewrites it.
STALE_CARGO = """#!/bin/sh
echo "stub-cargo $*"
case " $* " in *" --locked "*) exit 101 ;; esac
echo rewritten >Cargo.lock
"""
CLIPPY = "--all-targets -- -D warnings"


class PythonLockedCommandsTest(SetupCase):
    @unittest.skipUnless(shutil.which("uv"), "uv is not available")
    def test_real_uv_commands_run_with_a_matching_lockfile(self):
        target, lock = self.uv_project("fresh-lock")
        (target / "ruff.toml").write_text("")
        (target / "test_ok.py").write_text(
            "import unittest\n\n\nclass OkTest(unittest.TestCase):\n"
            "    def test_ok(self):\n        pass\n"
        )
        self.stub("ruff")
        self.box.env["PYTHON_CLI"] = "python -c print('ran')"
        for command, word in (("test", "OK"), ("lint", "stub-ruff check"), ("run", "ran")):
            with self.subTest(command):
                done = self.box.ravdo(target, command)
                self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
                self.assertIn(word, done.stdout + done.stderr)
                self.assertEqual((target / "uv.lock").read_bytes(), lock)

    @unittest.skipUnless(shutil.which("uv"), "uv is not available")
    def test_real_uv_commands_fail_on_a_stale_lockfile_and_leave_it_unchanged(self):
        target, lock = self.uv_project("stale-lock")
        (target / "ruff.toml").write_text("")
        self.make_stale(target)
        self.box.env["PYTHON_CLI"] = "python -c pass"
        for command in ("test", "lint", "run"):
            with self.subTest(command):
                (target / "uv.lock").write_bytes(lock)  # each command meets the stale one
                done = self.box.ravdo(target, command)
                self.assertEqual((target / "uv.lock").read_bytes(), lock)
                self.assertNotEqual(done.returncode, 0, done.stdout + done.stderr)
                self.assertIn("`--locked`", done.stderr)


class RustLockedCommandsTest(SetupCase):
    def test_with_a_stale_cargo_lock_test_and_lint_are_locked_and_leave_it_unchanged(self):
        target = self.project("stale-cargo", fixture="rust")
        self.stub("cargo")
        (self.box.base / "stub-bin" / "cargo").write_text(STALE_CARGO)
        for command, call in (("test", "test --locked"), ("lint", f"clippy --locked {CLIPPY}")):
            with self.subTest(command):
                (target / "Cargo.lock").write_bytes(STALE)
                done = self.box.ravdo(target, command)
                self.assertEqual((target / "Cargo.lock").read_bytes(), STALE)
                self.assertEqual(done.returncode, 101, done.stdout + done.stderr)
                self.assertIn(f"stub-cargo {call}\n", done.stdout)

    def test_without_a_cargo_lock_test_and_lint_run_as_before(self):
        target = self.project("unlocked-cargo", fixture="rust")
        self.stub("cargo")
        for command, call in (("test", "test"), ("lint", f"clippy {CLIPPY}")):
            with self.subTest(command):
                done = self.box.ravdo(target, command)
                self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
                self.assertIn(f"stub-cargo {call}\n", done.stdout)

    def test_extra_arguments_stay_after_the_preset_ones(self):
        target = self.project("args-cargo", fixture="rust", files={"Cargo.lock": ""})
        self.stub("cargo")
        for command, call in (
            ("test", "test --locked --quiet"),
            ("lint", f"clippy --locked {CLIPPY} --quiet"),
        ):
            with self.subTest(command):
                done = self.box.ravdo(target, command, "--quiet")
                self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
                self.assertIn(f"stub-cargo {call}\n", done.stdout)


if __name__ == "__main__":
    unittest.main()
