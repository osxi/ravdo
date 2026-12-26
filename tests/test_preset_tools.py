"""Doctor names the tool behind a preset command and says whether it runs (INS-039).

Fake tools on a private PATH. Every doctor run here also asserts that no project file changed."""

import contextlib
import io
import json
import os
import shutil
import sys
import time
import unittest
from pathlib import Path
from unittest.mock import patch

import support
from ravdo import config, doctor, preset_tools

PRESETS = support.REPO / "framework" / "presets"
BASICS = ("sh", "env", "git", "grep", "find", "tr", "dirname", "sleep")
SHIM = "echo 'No version is set for command {0}' >&2\necho 'Consider adding one' >&2\nexit 126\n"
RUFF = '[tool.ruff]\n[project]\nname = "demo"\n'
# A download that honors the proxy variables, as version managers do; it connects, then waits.
DOWNLOAD = (
    f'"{sys.executable}" -c \'import os, socket, time; '
    'host, port = os.environ["HTTPS_PROXY"].split("/")[-1].split(":"); '
    "socket.create_connection((host, int(port))); time.sleep(30)'\n"
)


def tree(root: Path) -> dict:
    return {
        str(p.relative_to(root)): p.read_bytes() if p.is_file() else None
        for p in root.rglob("*")
        if ".ravdo" not in p.parts
    }


class ToolsCase(unittest.TestCase):
    preset = ""

    def setUp(self):
        self.root = support.mkdtemp(prefix="ravdo-tools-")
        self.bin = support.mkdtemp(prefix="ravdo-tools-bin-")
        for name in BASICS:
            (self.bin / name).symlink_to(shutil.which(name))
        # Not a link: an interpreter finds its virtual environment from the path it is run by.
        self.fake("python3", f'exec "{sys.executable}" "$@"\n')
        (self.root / ".ravdo").mkdir()
        (self.root / ".ravdo" / "presets").symlink_to(PRESETS)

    def fake(self, name: str, body: str = "exit 0\n") -> None:
        path = self.bin / name
        path.write_text("#!/bin/sh\n" + body, encoding="utf-8")
        path.chmod(0o755)

    def write(self, **files: str) -> None:
        for name, text in files.items():
            self.file(name.replace("__", "."), text)

    def file(self, name: str, text: str = "", mode: int = 0o644) -> Path:
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        path.chmod(mode)
        return path

    def doctor(self, preset: str | None = None, **commands: str) -> tuple[int, str]:
        """Doctor's exit status and output; `commands` maps a [commands] key to its value."""
        preset = self.preset if preset is None else preset
        rows = "".join(f"{key} = {json.dumps(value)}\n" for key, value in commands.items())
        head = f"# Preset: {preset} (defaults < preset < your answers).\n" if preset else ""
        self.file("ravdo.toml", f'{head}[project]\nname = "demo"\nagents = []\n[commands]\n{rows}')
        before = tree(self.root)
        out = io.StringIO()
        env = {**os.environ, "PATH": str(self.bin), "HOME": str(self.bin)}
        with patch.dict(os.environ, env, clear=True), contextlib.redirect_stdout(out):
            rc = doctor.main(config.load(self.root), args=["--offline"])
        self.assertEqual(tree(self.root), before, "doctor changed a project file")
        return rc, out.getvalue()

    def tool(self, *names: str) -> dict[str, str]:
        wrapper = f"sh .ravdo/presets/{self.preset}/{self.preset}-tool"
        return {name: f"{wrapper} {name.replace('_', '-')}" for name in names}


class NoPresetTest(ToolsCase):
    def test_a_project_without_a_preset_keeps_its_output_and_runs_nothing(self):
        self.fake("cargo", "touch ran\nexit 1\n")
        rc, out = self.doctor(lint="cargo clippy", test="gone-tool", format="sh tools/format.sh")
        self.assertEqual(rc, 0, out)
        self.assertIn("ok      commands.lint: cargo\n", out)
        self.assertIn("missing commands.test: gone-tool\n", out)
        self.assertIn("ok      commands.format: sh\n", out)

    def test_a_command_with_shell_syntax_that_can_hide_a_failure_is_not_judged(self):
        tool = "sh .ravdo/presets/python/python-tool lint"
        self.write(pyproject__toml=RUFF)
        for command in (f"{tool} || true", f"{tool} | cat", f"X=$HOME {tool}", f"{tool}; true"):
            with self.subTest(command=command):
                rc, out = self.doctor("python", lint=command)
                self.assertEqual(rc, 0, out)
                self.assertNotIn("ruff", out)
        rc, out = self.doctor("python", lint=f"{tool} && mypy .")
        self.assertEqual(rc, 1, out)
        self.assertIn("MISSING commands.lint: ruff is not on PATH", out)


class PythonTest(ToolsCase):
    preset = "python"

    def test_each_job_names_its_tool(self):
        self.write(pyproject__toml=RUFF)
        self.fake("ruff", 'test "$1" = --version\n')
        rc, out = self.doctor(**self.tool("lint", "format", "format_check", "test"))
        self.assertEqual(rc, 0, out)
        for job in ("lint", "format", "format_check"):
            self.assertIn(f"ok      commands.{job}: ruff\n", out)
        self.assertIn("ok      commands.test: python3 (unittest)\n", out)

    def test_a_shim_that_does_not_run_is_a_problem_with_its_first_error_line(self):
        self.fake("ruff", SHIM.format("ruff"))
        rc, out = self.doctor(**self.tool("lint"))
        self.assertEqual(rc, 1, out)
        self.assertIn(
            "MISSING commands.lint: ruff is on PATH but does not run: "
            "No version is set for command ruff\n",
            out,
        )
        self.assertNotIn("Consider", out)

    def test_ruff_not_configured_is_information(self):
        rc, out = self.doctor(**self.tool("lint"))
        self.assertEqual(rc, 0, out)
        self.assertIn("info    commands.lint: not configured: python-tool: ruff not", out)

    def test_a_broken_interpreter_is_named(self):
        self.fake("python3", SHIM.format("python3"))
        self.write(**{"requirements-dev__txt": "pytest\n"})
        rc, out = self.doctor(**self.tool("test"))
        self.assertEqual(rc, 1, out)
        self.assertIn("commands.test: python3 is on PATH but does not run: No version is set", out)

    def test_a_declared_pytest_that_is_not_installed_is_a_problem(self):
        self.write(**{"requirements-dev__txt": "pytest\n"})
        body = 'case "$*" in *find_spec*) exit {0};; esac\n' + f'exec "{sys.executable}" "$@"\n'
        for code, status in ((100, 1), (0, 0)):
            with self.subTest(code=code):
                self.fake("python3", body.replace("{0}", str(code)))
                rc, out = self.doctor(**self.tool("test"))
                self.assertEqual(rc, status, out)
                self.assertIn(
                    "pytest is not installed for python3" if code else "ok      comm", out
                )

    def test_uv_run_is_named_but_never_started(self):
        self.write(pyproject__toml=RUFF, uv__lock='[[package]]\nname = "ruff"\n')
        self.fake("uv", 'test "$*" = --version || { touch ran; exit 1; }\n')
        rc, out = self.doctor(**self.tool("lint"))
        self.assertEqual(rc, 0, out)
        self.assertIn("ok      commands.lint: ruff through uv run", out)
        self.write(uv__lock='[[package]]\nname = "other"\n')
        rc, out = self.doctor(**self.tool("lint"))
        self.assertEqual(rc, 1, out)
        self.assertIn("ruff is not in uv.lock", out)

    def test_setup_that_will_refuse_is_reported_with_the_fix(self):
        self.write(**{"requirements-dev__txt": "ruff\n"})
        body = 'case "$*" in *base_prefix*) exit {0};; esac\n' + f'exec "{sys.executable}" "$@"\n'
        for code in (1, 0):
            with self.subTest(code=code):
                self.fake("python3", body.replace("{0}", str(code)))
                rc, out = self.doctor(**self.tool("setup"))
                self.assertEqual(rc, 0, out)  # check may still work with tools from elsewhere
                refused = "missing commands.setup: setup will refuse: no virtual environment"
                (self.assertIn if code else self.assertNotIn)(refused, out)
                (self.assertIn if code else self.assertNotIn)("fix:    python3 -m venv", out)

    def test_a_uv_lock_without_uv_is_reported_as_setup_says_it(self):
        self.write(uv__lock="", pyproject__toml=RUFF)
        _, out = self.doctor(**self.tool("setup"))
        self.assertIn("missing commands.setup: setup will refuse: uv.lock found but uv is", out)


class SafetyTest(ToolsCase):
    """A probe never waits for ever, and a tool that wants to download is not a problem."""

    preset = "python"

    def test_a_tool_that_hangs_is_stopped_with_its_children(self):
        # The first child leaves the session and keeps the output open after the rest is stopped.
        away = 'import subprocess; subprocess.Popen(["sleep", "20"], start_new_session=True)'
        self.fake("ruff", f"\"{sys.executable}\" -c '{away}'\nsleep 30\n")
        start = time.monotonic()
        with patch.object(preset_tools, "TIMEOUT", 1):
            rc, out = self.doctor(**self.tool("lint"))
        self.assertLess(time.monotonic() - start, 10)
        self.assertEqual(rc, 0, out)
        self.assertIn("info    commands.lint: ruff was not checked: no answer", out)

    def test_a_tool_that_reaches_for_the_network_is_stopped_and_not_a_problem(self):
        self.fake("ruff", DOWNLOAD)
        rc, out = self.doctor(**self.tool("lint"))
        self.assertEqual(rc, 0, out)
        self.assertIn("info    commands.lint: ruff was not checked: it would download", out)

    def test_downloads_are_turned_off_for_every_probe(self):
        checks = " && ".join(f'test "${name}" = "{v}"' for name, v in preset_tools.GUARDS.items())
        self.fake("ruff", checks + "\n")
        rc, out = self.doctor(**self.tool("lint"))
        self.assertIn("ok      commands.lint: ruff\n", out)
        for name in ("COREPACK_ENABLE_NETWORK", "COREPACK_ENABLE_AUTO_PIN", "RUSTUP_AUTO_INSTALL"):
            self.assertEqual(preset_tools.GUARDS[name], "0")
        self.assertEqual(preset_tools.GUARDS["GOTOOLCHAIN"], "local")

    def test_a_missing_version_that_a_run_would_install_is_not_a_problem(self):
        for text in (
            "Internal Error: Network access disabled by the environment; can't reach https://x",
            "error: toolchain '1.50.0-x86_64-unknown-linux-gnu' is not installed",
            "mise ERROR Tool not installed for shim: ruff",
        ):
            with self.subTest(text=text):
                self.fake("ruff", f'echo "{text}" >&2\nexit 1\n')
                rc, out = self.doctor(**self.tool("lint"))
                self.assertEqual(rc, 0, out)
                self.assertIn("info    commands.lint: ruff was not checked", out)


class NodeTest(ToolsCase):
    preset = "node"

    def setUp(self):
        super().setUp()
        self.fake("npm", 'test "$*" = --version || { touch ran; exit 1; }\necho 10.9.9\n')

    def package(self, **data) -> None:
        self.write(package__json=json.dumps(data))

    def test_a_script_names_its_first_tool(self):
        self.package(scripts={"lint": "NODE_ENV=x eslint .", "test": "node --test"})
        rc, out = self.doctor(**self.tool("lint"))
        self.assertEqual(rc, 1, out)
        self.assertIn("MISSING commands.lint: eslint is not installed (npm run lint)", out)
        self.file("node_modules/.bin/eslint", "#!/bin/sh\ntest $1 = --version\n", 0o755)
        self.fake("node", "touch ran\n")
        rc, out = self.doctor(**self.tool("lint", "test", "format"))
        self.assertEqual(rc, 0, out)
        self.assertIn("ok      commands.lint: eslint (npm run lint)\n", out)
        self.assertIn("ok      commands.test: node (npm run test; node was found, not run)", out)
        self.assertIn("info    commands.format: not configured: node-tool: no format", out)

    def test_an_installed_tool_that_does_not_run_is_a_problem(self):
        self.package(eslintConfig={})
        self.file("node_modules/.bin/eslint", "#!/bin/sh\necho broken >&2\nexit 1\n", 0o755)
        rc, out = self.doctor(**self.tool("lint"))
        self.assertEqual(rc, 1, out)
        self.assertIn("eslint is installed but does not run: broken", out)

    def test_a_tool_that_npm_exec_would_fetch_is_not_a_problem(self):
        self.package(prettier={})
        rc, out = self.doctor(**self.tool("format"))
        self.assertEqual(rc, 0, out)
        self.assertIn("info    commands.format: prettier is not installed (npm exec)", out)
        self.package(scripts={"format": "prettier --write ."})  # format-check: npm exec --no
        rc, out = self.doctor(**self.tool("format_check"))
        self.assertEqual(rc, 1, out)
        self.assertIn("MISSING commands.format_check: prettier is not installed", out)

    def test_a_script_that_installs_first_is_not_a_problem(self):
        self.package(scripts={"prelint": "npm ci", "lint": "eslint ."})
        rc, out = self.doctor(**self.tool("lint"))
        self.assertEqual(rc, 0, out)
        self.assertIn("info    commands.lint: eslint is not installed", out)

    def test_the_lockfile_manager_is_probed(self):
        self.package(eslintConfig={})
        for lock, manager in (("yarn.lock", "yarn"), ("pnpm-lock.yaml", "pnpm")):
            with self.subTest(manager=manager):
                path = self.file(lock)
                rc, out = self.doctor(**self.tool("lint"))
                self.assertEqual(rc, 1, out)
                self.assertIn(f"MISSING commands.lint: {manager} is not on PATH", out)
                self.fake(manager, "echo 1.22.22\n")
                rc, out = self.doctor(**self.tool("lint"))
                self.assertEqual(rc, 1, out)
                self.assertIn("eslint is not installed", out)
                path.unlink()


class RustGoTest(ToolsCase):
    def test_rust_names_cargo_and_a_missing_component(self):
        self.preset = "rust"
        self.fake(
            "cargo",
            'case "$*" in --version|"fmt --version") exit 0;; "clippy --version") '
            "echo \"error: 'cargo-clippy' is not installed for the toolchain 'stable-x'.\" >&2;"
            " exit 1;; esac\ntouch ran\nexit 1\n",
        )
        rc, out = self.doctor(**self.tool("test", "lint"), format="cargo fmt --all")
        self.assertEqual(rc, 1, out)
        self.assertIn("ok      commands.test: cargo\n", out)
        self.assertIn("ok      commands.format: cargo fmt\n", out)
        self.assertIn("commands.lint: cargo clippy does not run: error: 'cargo-clippy' is", out)

    def test_go_commands_are_probed(self):
        self.preset = "go"
        self.fake("go", 'test "$*" = version\n')
        self.fake("gofmt", 'test "$#" = 0 && echo broken >&2 && exit 1\ntouch ran\n')
        rc, out = self.doctor(
            **self.tool("format_check"), lint="go vet ./...", test="go test ./..."
        )
        self.assertEqual(rc, 1, out)
        self.assertIn("ok      commands.lint: go\n", out)
        self.assertIn("ok      commands.test: go\n", out)
        self.assertIn("commands.format_check: gofmt is on PATH but does not run: broken", out)


class RailsTest(ToolsCase):
    preset = "rails"

    def setUp(self):
        super().setUp()
        self.write(Gemfile="")

    def test_bundler_is_asked_for_the_gem_without_starting_it(self):
        self.write(Gemfile__lock="    rubocop (1.0)\n")
        body = 'case "$*" in --version) exit 0;; "exec ruby -e "*) {0};; esac\ntouch ran\nexit 1\n'
        self.fake("bundle", body.replace("{0}", 'test "$BUNDLE_FROZEN" = true; exit $?'))
        rc, out = self.doctor(**self.tool("lint", "test"))
        self.assertEqual(rc, 0, out)
        self.assertIn("ok      commands.lint: rubocop (bundle exec)\n", out)
        self.assertIn("ok      commands.test: rails (bundle exec)\n", out)
        for text, status in (("Could not find rubocop-1.0", 1), ("frozen mode is set", 0)):
            with self.subTest(text=text):
                self.fake("bundle", body.replace("{0}", f"echo '{text}' >&2; exit 7"))
                rc, out = self.doctor(**self.tool("lint"))
                self.assertEqual(rc, status, out)
                self.assertIn(text, out)

    def test_without_a_lockfile_bundler_would_write_one_so_only_bundle_runs(self):
        self.write(__rubocop__yml="")
        self.fake("bundle", 'test "$*" = --version || { touch Gemfile.lock; exit 1; }\n')
        rc, out = self.doctor(**self.tool("lint"))
        self.assertEqual(rc, 0, out)
        self.assertIn("ok      commands.lint: rubocop (bundle exec; rubocop was not run", out)

    def test_a_stub_is_never_started(self):
        stub = self.file("bin/rubocop", "#!/usr/bin/env bash\ntouch ran\n", 0o755)
        rc, out = self.doctor(**self.tool("lint"))
        self.assertEqual(rc, 0, out)
        self.assertIn("ok      commands.lint: bin/rubocop (found, not run)\n", out)
        stub.chmod(0o644)
        rc, out = self.doctor(**self.tool("lint"))
        self.assertEqual(rc, 1, out)
        self.assertIn("bin/rubocop is not executable", out)


class GodotTest(ToolsCase):
    preset = "godot"

    def test_gdtoolkit_3_resolution_agrees_with_execution(self):
        self.write(a__gd="extends Node\n")
        self.fake("gdlint", 'echo "gdlint 3.5.0"\n')
        self.fake("gdformat", 'echo "gdformat 3.5.0"\n')
        self.fake("uvx", 'test "$*" = --version || exit 1\n')
        commands = self.tool("lint", "format", "format_check")
        rc, out = self.doctor(**commands)
        self.assertEqual(rc, 0, out)
        for job, name in (
            ("lint", "gdlint"),
            ("format", "gdformat"),
            ("format_check", "gdformat"),
        ):
            self.assertIn(f"commands.{job}: {name} through uvx", out)
        (self.bin / "uvx").unlink()
        rc, out = self.doctor(**commands)
        self.assertEqual(rc, 1, out)
        self.assertIn("gdlint 3.5.0", out)
        self.assertIn("gdformat 3.5.0", out)

    def test_godot_and_gdtoolkit(self):
        self.write(a__gd="extends Node\n")
        self.file("addons/gdUnit4/bin/GdUnitCmdTool.gd")
        version = 'test "$*" = --version || { touch ran; exit 1; }\n'
        self.fake("my-godot", version + "echo 4.7.2.stable\nexit 255\n")
        self.fake("uvx", version)
        commands = self.tool("lint", "test")
        commands["test"] = "GODOT=my-godot " + commands["test"]
        rc, out = self.doctor(**commands)
        self.assertEqual(rc, 0, out)
        self.assertIn("ok      commands.test: my-godot\n", out)
        self.assertIn("ok      commands.lint: gdlint through uvx", out)
        (self.bin / "uvx").unlink()
        rc, out = self.doctor(**self.tool("lint", "test"))
        self.assertEqual(rc, 1, out)
        self.assertIn("MISSING commands.test: godot is not on PATH", out)
        self.assertIn("MISSING commands.lint: gdlint and uvx not found", out)


if __name__ == "__main__":
    unittest.main()
