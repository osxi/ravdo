"""`ravdo setup` (RV-119): the launcher's Python guard, the setup command and the doctor hint."""

import ast
import contextlib
import io
import os
import re
import subprocess
import sys
import tomllib
import unittest
from pathlib import Path
from unittest.mock import patch

import support
from ravdo import config, doctor, presets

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
    env.update(support.SHARE_OFF)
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
        self.assertRegex(
            cfg.get("commands", "setup"),
            r"^asdf install && env UV_CACHE_DIR=.uv-cache UV_TOOL_DIR=.uv-cache/tools "
            r"uvx ruff@\d+\.\d+\.\d+ --version$",
        )


class RepoRuffTest(unittest.TestCase):
    """ravdo's own ruff is a pinned uvx run; nothing installs it with pip."""

    PIN = r"\d+\.\d+\.\d+"

    def command(self, name: str) -> str:
        return config.load(support.REPO).get("commands", name)

    def test_format_and_lint_run_a_pinned_ruff_through_uvx(self):
        prefix = r"^env UV_CACHE_DIR=\.uv-cache UV_TOOL_DIR=\.uv-cache/tools uvx"
        self.assertRegex(self.command("format"), rf"{prefix} ruff@{self.PIN} format ")
        self.assertRegex(self.command("lint"), rf"{prefix} ruff@{self.PIN} check ")

    def test_every_command_pins_the_same_ruff(self):
        commands = " ".join(
            self.command(name) for name in ("setup", "format", "format_check", "lint")
        )
        pins = re.findall(r"\bruff(\S*)", commands)
        self.assertEqual(len(pins), 4, commands)
        self.assertEqual(len(set(pins)), 1, commands)
        self.assertRegex(pins[0], rf"^@{self.PIN}$")

    def test_repo_tool_commands_use_an_ignored_worktree_cache(self):
        root = project()
        bindir = root / "bin"
        bindir.mkdir()
        for name, body in (
            ("asdf", "exit 0"),
            ("uvx", 'printf "%s\\n" "$UV_CACHE_DIR"'),
        ):
            tool = bindir / name
            tool.write_text(f"#!/bin/sh\n{body}\n", encoding="utf-8")
            tool.chmod(0o755)
        commands = "\n".join(
            f'{name} = "{self.command(name)}"' for name in ("setup", "format", "lint")
        )
        (root / "ravdo.toml").write_text(f"[commands]\n{commands}\n", encoding="utf-8")
        with patch.dict(
            os.environ, {"PATH": f"{bindir}:{os.environ['PATH']}", "UV_CACHE_DIR": "/outside-cache"}
        ):
            for name in ("setup", "format", "lint"):
                with self.subTest(command=name):
                    out = ravdo(root, name)
                    self.assertEqual(out.returncode, 0, out.stderr)
                    self.assertEqual(out.stdout.strip(), ".uv-cache")
        ignored = subprocess.run(
            ["git", "check-ignore", ".uv-cache/cache-entry"],
            cwd=support.REPO,
            capture_output=True,
            text=True,
        )
        self.assertEqual(ignored.returncode, 0, ignored.stderr)

    def test_no_pip_requirements_file_remains(self):
        self.assertFalse((support.REPO / "requirements-dev.txt").exists())
        workflow = (support.REPO / ".github/workflows/ci.yml").read_text(encoding="utf-8")
        self.assertNotIn("requirements-dev", workflow)
        self.assertRegex(workflow, rf"pip install uv=={self.PIN}")

    def test_uv_and_ruff_are_credited_under_allowed_licenses(self):
        licensing = config.load(support.REPO).get("licensing")
        credits = support.REPO / licensing["credits"]
        self.assertTrue(credits.is_file(), credits.name)
        lines = credits.read_text(encoding="utf-8").splitlines()
        for tool, names in (("uv", ("MIT", "Apache-2.0")), ("ruff", ("MIT",))):
            with self.subTest(tool=tool):
                entry = [line for line in lines if line.startswith(f"- {tool},")]
                self.assertEqual(len(entry), 1, lines)
                self.assertIn(f"https://github.com/astral-sh/{tool}", entry[0])
                for name in names:
                    self.assertIn(name, entry[0])
                    self.assertIn(name, licensing["allowlist"])


class DoctorSetupHintTest(unittest.TestCase):
    """The hint is for a ruff run as a Python module, which `ravdo setup` may have to install."""

    HINT = "fix: .ravdo/ravdo setup"
    MODULE = {"setup": "true", "format": "python3 -m ruff format ."}
    UVX = {"setup": "uvx ruff@1.2.3 --version", "format": "uvx ruff@1.2.3 format ."}

    def report(self, commands: dict, ruff_present: bool = False, uvx_found: bool = True):
        root = support.mkdtemp()
        (root / ".ravdo").mkdir()
        data = config.merge(config.DEFAULTS, {"project": {"name": "synthetic"}})
        cfg = config.Config(root, config.merge(data, {"commands": commands}))
        output = io.StringIO()
        with (
            contextlib.redirect_stdout(output),
            patch.object(
                doctor.shutil,
                "which",
                side_effect=lambda exe: None if exe == "uvx" and not uvx_found else "tool",
            ),
            patch("importlib.util.find_spec", return_value=object() if ruff_present else None),
        ):
            rc = doctor.main(cfg, args=["--offline"])
        return rc, output.getvalue()

    def test_hint_when_setup_is_configured_and_the_ruff_module_is_missing(self):
        rc, out = self.report(self.MODULE)
        self.assertIn(self.HINT, out)
        self.assertEqual(rc, 0, out)  # a missing dev tool is not a doctor problem

    def test_no_hint_for_a_uvx_ruff(self):
        rc, out = self.report(self.UVX)
        self.assertEqual(rc, 0, out)
        self.assertIn("ok      commands.format: uvx", out)
        self.assertNotIn(self.HINT, out)

    def test_no_hint_when_the_ruff_module_is_present(self):
        _, out = self.report(self.MODULE, ruff_present=True)
        self.assertNotIn(self.HINT, out)

    def test_no_hint_without_a_setup_command(self):
        _, out = self.report({"format": self.MODULE["format"]})
        self.assertNotIn(self.HINT, out)

    def test_no_hint_when_no_command_runs_the_ruff_module(self):
        for command in ("black .", "ruff check", "python3 -m ruff_lsp", "python3 -m black ruff"):
            with self.subTest(command=command):
                _, out = self.report({"setup": "true", "lint": command})
                self.assertNotIn(self.HINT, out)

    def test_missing_uvx_is_reported_without_failing_doctor(self):
        rc, out = self.report(self.UVX, uvx_found=False)
        self.assertEqual(rc, 0, out)
        self.assertIn("missing commands.format: uvx", out)


class DoctorPresetSetupTest(unittest.TestCase):
    """RV-171: doctor offers the recorded preset's setup default to a project without one."""

    MARK = "add under [commands] in ravdo.toml: "

    def report(self, preset: str | None = "python", tables: str = ""):
        root = support.mkdtemp()
        (root / ".ravdo").mkdir()
        head = presets.header(preset) if preset else ""
        text = f'{head}[project]\nname = "synthetic"\n{tables}'
        (root / "ravdo.toml").write_text(text, encoding="utf-8")
        output = io.StringIO()
        with (
            contextlib.redirect_stdout(output),
            patch.object(doctor.shutil, "which", return_value="tool"),
        ):
            rc = doctor.main(config.load(root), args=["--offline"])
        self.assertEqual((root / "ravdo.toml").read_text(encoding="utf-8"), text)
        return rc, output.getvalue()

    def offered(self, out: str) -> list[str]:
        return [line.split(self.MARK)[1] for line in out.splitlines() if self.MARK in line]

    def test_prints_the_line_each_preset_with_a_default_offers(self):
        with_default = []
        for name in presets.names():
            expected = presets.load(name).config.get("commands", {}).get("setup")
            if not expected:
                continue
            with_default.append(name)
            with self.subTest(preset=name):
                rc, out = self.report(name)
                self.assertEqual(rc, 0, out)
                (added,) = self.offered(out)
                self.assertEqual(
                    tomllib.loads(f"[commands]\n{added}")["commands"]["setup"], expected
                )
                self.assertIn(f"info    no setup command; the {name} preset", out)
        self.assertIn("python", with_default)

    def test_silent_when_there_is_nothing_to_offer(self):
        cases = {
            "setup set": ("python", '[commands]\nsetup = "true"\n'),
            # A second `setup =` line under [commands] would not be valid TOML.
            "setup empty": ("python", '[commands]\nsetup = ""\n'),
            "setup overridden": ("python", '[commands.override]\nsetup = "tools/setup"\n'),
            "no preset recorded": (None, ""),
            "godot has no default": ("godot", ""),
            "generic has no default": ("generic", ""),
            "unknown preset": ("synthetic-unknown", ""),
            "a preset file, not a name": ("./synthetic.toml", ""),
        }
        for label, (preset, tables) in cases.items():
            with self.subTest(label):
                _, out = self.report(preset, tables)
                self.assertEqual(self.offered(out), [], out)
                self.assertIn("doctor: ", out)

    def test_an_unreadable_preset_does_not_break_doctor(self):
        for label, content in (("not TOML", b"[commands\n"), ("not UTF-8", b"\xff\xfe")):
            folder = support.mkdtemp()
            (folder / "python.toml").write_bytes(content)
            with self.subTest(label), patch.object(presets, "PRESET_DIR", folder):
                rc, out = self.report()
                self.assertEqual(rc, 0, out)
                self.assertEqual(self.offered(out), [], out)

    def test_a_project_preset_adapter_is_not_run_and_hides_the_bundled_default(self):
        marker = support.mkdtemp() / "ran"
        plugin = support.mkdtemp() / "ravdo-preset-python"
        plugin.write_text(f"#!/bin/sh\ntouch '{marker}'\n", encoding="utf-8")
        plugin.chmod(0o755)
        _, out = self.report(tables=f'[plugins]\ndir = "{plugin.parent}"\n')
        self.assertEqual(self.offered(out), [], out)
        self.assertFalse(marker.exists())


if __name__ == "__main__":
    unittest.main()
