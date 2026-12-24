"""RV-206, RV-219: preset commands leave a committed lockfile unchanged, even a stale one."""

import shutil
import subprocess
import unittest

import support
from test_preset_setup import MEMBER_CARGO, PIP_INSTALL, SetupCase, pyproject

STALE = b"# synthetic stale lockfile\n"
# Stands in for cargo with a stale Cargo.lock: --locked fails, anything else rewrites it.
STALE_CARGO = """#!/bin/sh
echo "stub-cargo $*"
case " $* " in *" --locked "*) exit 101 ;; esac
echo rewritten >Cargo.lock
"""
CLIPPY = "--all-targets -- -D warnings"
# Stands in for uv in a workspace whose root is one folder up: it names that root and prints
# every other call.
MEMBER_UV = """#!/bin/sh
[ "$*" != "workspace dir" ] || { dirname "$PWD"; exit 0; }
echo "stub-uv $*"
"""
# What each Python preset command asks `uv run --locked` for, with a ruff config and PYTHON_CLI.
UV_CALLS = (
    ("test", "python .ravdo/presets/python/budget_runner.py unittest"),
    ("lint", "ruff check --config extend-exclude=['.ravdo']"),
    ("format", "ruff format --config extend-exclude=['.ravdo']"),
    ("format_check", "ruff format --check --config extend-exclude=['.ravdo']"),
    ("run", "mycli"),
    ("shot", "mycli"),
)


class PythonStubLockedCommandsTest(SetupCase):
    """The commands ask uv for --locked; the real-uv tests below (full only) show what it does."""

    def test_each_command_runs_through_uv_locked_and_keeps_its_status(self):
        files = {"uv.lock": "", "ruff.toml": ""}
        target = self.project("stub-uv", "--preset", "python", files=files)
        self.stub("uv", code=1)  # as a stale lockfile does
        self.box.env["PYTHON_CLI"] = "mycli"
        for command, call in UV_CALLS:
            with self.subTest(command):
                done = self.run_configured(target, command)
                self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
                self.assertIn(f"stub-uv run --locked {call}\n", done.stdout)

    def test_a_member_uses_the_root_lockfile_and_a_folder_without_a_manifest_does_not(self):
        member = self.project("ws/demo", "--preset", "python")
        plain = self.project("ws/plain", "--preset", "python")
        (member.parent / "uv.lock").write_text("")
        (member / "pyproject.toml").write_text(pyproject("demo"))
        (member / "ruff.toml").write_text("")
        self.stub("uv")
        (self.box.base / "stub-bin" / "uv").write_text(MEMBER_UV)
        self.box.env["PYTHON_CLI"] = "mycli"
        for command, call in UV_CALLS:
            with self.subTest(command):
                done = self.run_configured(member, command)
                self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
                self.assertIn(f"stub-uv run --locked {call}\n", done.stdout)
        self.assertEqual(self.setup_output(member), "stub-uv sync --locked")
        # Without a pyproject.toml uv would answer for the workspace above, so it is not asked.
        (plain / "requirements-dev.txt").write_text("# no requirements\n")
        self.box.env["PYTHON_TOOL_DRY"] = "1"
        self.assertEqual(self.setup_output(plain), f"python3 {PIP_INSTALL}")


class PythonLockedCommandsTest(SetupCase):
    def run_command(self, folder, command):
        """format_check is a [commands] entry that `check` runs; it has no ravdo command."""
        if command == "format_check":
            return self.run_configured(folder, command)
        return self.box.ravdo(folder, command)

    @support.slow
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

    @support.slow
    @unittest.skipUnless(shutil.which("uv"), "uv is not available")
    def test_real_uv_commands_fail_on_a_stale_lockfile_and_leave_it_unchanged(self):
        target, lock = self.uv_project("stale-lock")
        (target / "ruff.toml").write_text("")
        self.make_stale(target)
        self.box.env["PYTHON_CLI"] = "python -c pass"
        for command in ("test", "lint", "format", "format_check", "run", "shot"):
            with self.subTest(command):
                (target / "uv.lock").write_bytes(lock)  # each command meets the stale one
                done = self.run_command(target, command)
                self.assertEqual((target / "uv.lock").read_bytes(), lock)
                self.assertNotEqual(done.returncode, 0, done.stdout + done.stderr)
                self.assertIn("`--locked`", done.stdout + done.stderr)  # shot prints both on stdout

    @support.slow
    @unittest.skipUnless(shutil.which("uv"), "uv is not available")
    def test_real_uv_member_commands_fail_on_a_stale_root_lockfile_and_leave_it_unchanged(self):
        member, root, lock = self.uv_workspace()
        (member / "ruff.toml").write_text("")
        self.make_stale(member)  # the member's manifest now asks for a dependency the root lacks
        self.box.env["PYTHON_CLI"] = "python -c pass"
        for command in ("test", "lint", "format", "format_check", "run", "shot"):
            with self.subTest(command):
                done = self.run_command(member, command)
                self.assertEqual((root / "uv.lock").read_bytes(), lock)
                self.assertFalse((member / "uv.lock").exists())
                self.assertNotEqual(done.returncode, 0, done.stdout + done.stderr)
                self.assertIn("`--locked`", done.stdout + done.stderr)


class RustLockedCommandsTest(SetupCase):
    def test_with_a_stale_cargo_lock_test_and_lint_are_locked_and_leave_it_unchanged(self):
        target = self.project("stale-cargo", fixture="rust")
        self.stub("cargo")
        (self.box.base / "stub-bin" / "cargo").write_text(STALE_CARGO)
        for command, call in (("test", "test --locked"), ("lint", f"clippy --locked {CLIPPY}")):
            with self.subTest(command):
                (target / "Cargo.lock").write_bytes(STALE)
                done = self.run_configured(target, command)
                self.assertEqual((target / "Cargo.lock").read_bytes(), STALE)
                self.assertEqual(done.returncode, 101, done.stdout + done.stderr)
                self.assertIn(f"stub-cargo {call}\n", done.stdout)

    def test_without_a_cargo_lock_test_and_lint_run_as_before(self):
        target = self.project("unlocked-cargo", fixture="rust")
        self.stub("cargo")
        for command, call in (("test", "test"), ("lint", f"clippy {CLIPPY}")):
            with self.subTest(command):
                done = self.run_configured(target, command)
                self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
                self.assertIn(f"stub-cargo {call}\n", done.stdout)

    def test_a_member_is_locked_and_leaves_a_stale_root_lock_unchanged(self):
        member = self.project("cargo-ws/member", fixture="rust")
        self.stub("cargo")
        (self.box.base / "stub-bin" / "cargo").write_text(MEMBER_CARGO)
        lock = member.parent / "Cargo.lock"
        for command, call in (("test", "test --locked"), ("lint", f"clippy --locked {CLIPPY}")):
            with self.subTest(command):
                lock.write_bytes(STALE)
                done = self.run_configured(member, command)
                self.assertEqual(lock.read_bytes(), STALE)
                self.assertEqual(done.returncode, 101, done.stdout + done.stderr)
                self.assertIn(f"stub-cargo {call}\n", done.stdout)

    def test_a_member_of_a_workspace_without_a_lockfile_runs_as_before(self):
        member = self.project("cargo-ws2/member", fixture="rust")
        self.stub("cargo")
        (self.box.base / "stub-bin" / "cargo").write_text(MEMBER_CARGO)
        done = self.box.ravdo(member, "test")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertIn("stub-cargo test\n", done.stdout)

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


@support.slow
@unittest.skipUnless(shutil.which("cargo"), "cargo is not available")
class RustRealCargoTest(SetupCase):
    """RV-220, RV-209: setup and the commands against real Cargo (offline), not a stub."""

    STALE_LOCK = b'version = 4\n\n[[package]]\nname = "demo"\nversion = "0.0.1"\n'

    def real_cargo(self):
        self.box.env["CARGO_NET_OFFLINE"] = "true"
        self.box.env["CARGO_TARGET_DIR"] = str(self.box.base / "cargo-target")

    def check_commands(self, folder, lock):
        for command in ("setup", "test", "lint", "format"):
            with self.subTest(command):
                lock.write_bytes(self.STALE_LOCK)  # each command meets the stale one
                done = self.box.ravdo(folder, command)
                self.assertEqual(lock.read_bytes(), self.STALE_LOCK)
                if command == "format":  # rustfmt never reads the lockfile
                    self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
                else:
                    self.assertNotEqual(done.returncode, 0, done.stdout + done.stderr)
                    self.assertIn("--locked", done.stdout + done.stderr)

    def test_a_stale_cargo_lock_stays_byte_for_byte_unchanged(self):
        target = self.project("real-stale", fixture="rust")
        self.real_cargo()
        self.check_commands(target, target / "Cargo.lock")

    def test_a_stale_workspace_root_lock_stays_unchanged_from_a_member(self):
        member = self.project("real-ws/member", fixture="rust")
        (member.parent / "Cargo.toml").write_text('[workspace]\nmembers = ["member"]\n')
        self.real_cargo()
        self.check_commands(member, member.parent / "Cargo.lock")
        self.assertFalse((member / "Cargo.lock").exists())


if __name__ == "__main__":
    unittest.main()


class PythonLockNoticeTest(SetupCase):
    """RV-215: without uv, commands run the tool directly and say uv.lock was not used."""

    COMMANDS = ("test", "lint", "format", "format-check", "run", "shot")

    def run_without_uv(self, target, command):
        tools = self.box.base / "only-bin"
        tools.mkdir(exist_ok=True)
        for tool, script in (
            ("python3", 'echo "stub-python3 $*"; exit 7'),
            ("ruff", 'echo "stub-ruff $*"; exit 7'),
            ("mycli", 'echo "stub-mycli $*"; exit 7'),
        ):
            (tools / tool).write_text(f"#!/bin/sh\n{script}\n")
            (tools / tool).chmod(0o755)
        for tool in ("grep", "mkdir", "cat"):
            if not (tools / tool).exists():
                (tools / tool).symlink_to(shutil.which(tool))
        env = {"PATH": str(tools), "PYTHON_CLI": "mycli"}
        return subprocess.run(
            [shutil.which("sh"), ".ravdo/presets/python/python-tool", command],
            cwd=target,
            env=env,
            capture_output=True,
            text=True,
        )

    def test_each_command_says_uv_lock_was_not_used_and_keeps_the_tool_status(self):
        target = self.project("nolock-uv", "--preset", "python", files={"uv.lock": ""})
        (target / "ruff.toml").write_text("")
        for command in self.COMMANDS:
            with self.subTest(command):
                done = self.run_without_uv(target, command)
                self.assertEqual(done.returncode, 7, done.stdout + done.stderr)
                self.assertIn("uv.lock was not used", done.stderr)
                self.assertIn("stub-", done.stdout)

    def test_without_a_lockfile_nothing_is_said(self):
        target = self.project("nolock", "--preset", "python")
        (target / "ruff.toml").write_text("")
        for command in self.COMMANDS:
            with self.subTest(command):
                done = self.run_without_uv(target, command)
                self.assertEqual(done.returncode, 7, done.stdout + done.stderr)
                self.assertNotIn("uv.lock", done.stderr)
