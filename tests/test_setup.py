"""`ravdo setup` (RV-119): the launcher's Python guard, the setup command and the doctor hint."""

import ast
import contextlib
import io
import os
import subprocess
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

import support
from ravdo import config, doctor

LAUNCHER = support.REPO / "framework" / "ravdo"
OLD = "(3, 9, 6, 'final', 0)"
RUN_AS_OLD = (
    "import runpy, sys; sys.version_info = {old}; sys.argv = ['ravdo', 'version']; "
    "runpy.run_path({path!r}, run_name='__main__')"
)


def old_python() -> str | None:
    """A real interpreter older than 3.11 on this machine, if any."""
    for exe in ("/usr/bin/python3",):
        if not os.access(exe, os.X_OK):
            continue
        out = subprocess.run(
            [exe, "-c", "import sys; print(sys.version_info < (3, 11))"],
            capture_output=True,
            text=True,
        )
        if out.stdout.strip() == "True":
            return exe
    return None


class LauncherGuardTest(unittest.TestCase):
    def test_fake_old_interpreter_gets_the_message_and_no_traceback(self):
        code = RUN_AS_OLD.format(old=OLD, path=str(LAUNCHER))
        out = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True)
        self.assertNotEqual(out.returncode, 0)
        self.assertIn(
            "ravdo needs Python 3.11+ (found 3.9.6); with asdf or mise run: asdf install",
            out.stderr,
        )
        self.assertNotIn("Traceback", out.stderr)

    def test_current_interpreter_still_runs(self):
        out = subprocess.run([sys.executable, str(LAUNCHER), "version"], capture_output=True)
        self.assertEqual(out.returncode, 0, out.stderr)

    def test_launcher_uses_only_python_3_6_syntax(self):
        ast.parse(LAUNCHER.read_text(encoding="utf-8"), feature_version=(3, 6))

    @unittest.skipUnless(old_python(), "no Python older than 3.11 on this machine")
    def test_real_old_interpreter(self):
        out = subprocess.run(
            [old_python(), str(LAUNCHER), "version"], capture_output=True, text=True
        )
        self.assertNotEqual(out.returncode, 0)
        self.assertIn("ravdo needs Python 3.11+ (found 3.", out.stderr)
        self.assertNotIn("Traceback", out.stderr)


def project(commands: str = "") -> Path:
    root = support.mkdtemp()
    (root / "ravdo.toml").write_text(
        f'[project]\nname = "demo"\nprefix = "dm"\n[commands]\n{commands}', encoding="utf-8"
    )
    return root


def ravdo(root: Path, *args: str) -> subprocess.CompletedProcess:
    env = {k: v for k, v in os.environ.items() if not k.startswith("RAVDO_")}
    return subprocess.run([str(LAUNCHER), *args], cwd=root, env=env, capture_output=True, text=True)


class SetupCommandTest(unittest.TestCase):
    def test_runs_the_configured_command_in_the_project_root(self):
        root = project('setup = "pwd > setup.out && echo done"\n')
        out = ravdo(root, "setup")
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertEqual(Path((root / "setup.out").read_text().strip()).resolve(), root.resolve())

    def test_failure_exit_code_is_passed_through(self):
        root = project('setup = "exit 5"\n')
        self.assertEqual(ravdo(root, "setup").returncode, 5)

    def test_unconfigured_setup_fails_clearly(self):
        out = ravdo(project(), "setup")
        self.assertEqual(out.returncode, 2)
        self.assertIn("no 'setup' command in ravdo.toml [commands]", out.stderr)
        self.assertNotIn("Traceback", out.stderr)

    def test_usage_lists_setup(self):
        self.assertIn("setup", ravdo(project(), "help").stdout)

    def test_this_repo_defines_setup(self):
        cfg = config.load(support.REPO)
        self.assertEqual(
            cfg.get("commands", "setup"),
            "asdf install && python3 -m pip install -r requirements-dev.txt",
        )


class DoctorSetupHintTest(unittest.TestCase):
    HINT = "fix: .ravdo/ravdo setup"

    def report(self, commands: dict, ruff_present: bool):
        root = support.mkdtemp()
        (root / ".ravdo").mkdir()
        data = config.merge(config.DEFAULTS, {"project": {"name": "synthetic"}})
        cfg = config.Config(root, config.merge(data, {"commands": commands}))
        output = io.StringIO()
        with (
            contextlib.redirect_stdout(output),
            patch.object(doctor.shutil, "which", return_value="tool"),
            patch.object(doctor, "ruff_available", return_value=ruff_present),
        ):
            rc = doctor.main(cfg)
        return rc, output.getvalue()

    def test_hint_when_setup_is_configured_and_ruff_is_missing(self):
        rc, out = self.report({"setup": "true", "format": "python3 -m ruff format ."}, False)
        self.assertIn(self.HINT, out)
        self.assertEqual(rc, 0, out)  # a missing dev tool is not a doctor problem

    def test_no_hint_when_ruff_is_present(self):
        _, out = self.report({"setup": "true", "format": "python3 -m ruff format ."}, True)
        self.assertNotIn(self.HINT, out)

    def test_no_hint_without_a_setup_command(self):
        _, out = self.report({"format": "python3 -m ruff format ."}, False)
        self.assertNotIn(self.HINT, out)

    def test_no_hint_when_no_command_uses_ruff(self):
        _, out = self.report({"setup": "true", "format": "black ."}, False)
        self.assertNotIn(self.HINT, out)


if __name__ == "__main__":
    unittest.main()
