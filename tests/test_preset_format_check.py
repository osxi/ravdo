"""PRE-052: the presets set format_check, so `check` stops on unformatted files before `test`.

The formatters are fakes on PATH: each one reports the project as unformatted while a file named
`ugly` exists, the way the real tool in that mode would.
"""

import json
import os
import shutil
import subprocess
import unittest
from pathlib import Path

import support
from ravdo import presets
from test_install import InstallTestCase

# What each preset sets. Rails has none: its check form is `rubocop`, which `lint` already runs.
FORMAT_CHECK = {
    "go": "sh .ravdo/presets/go/go-tool format-check",
    "godot": "sh .ravdo/presets/godot/godot-tool format-check",
    "node": "sh .ravdo/presets/node/node-tool format-check",
    "python": "sh .ravdo/presets/python/python-tool format-check",
    "rust": "cargo fmt --all --check",
}
# ravdo's own and generated files: prettier must neither judge nor rewrite them.
PRETTIER_PATHS = (
    ". !.ravdo/** !backlog/** !docs/records/** !docs/process/charter.md !AGENTS.md !CLAUDE.md"
)
RUFF_EXCLUDE = "--config extend-exclude=['.ravdo']"
SYSTEM_TOOLS = ("sh", "python3", "grep", "find", "tr", "xargs", "cat", "mktemp", "rm")


def fake(bindir: Path, name: str, body: str) -> None:
    path = bindir / name
    path.write_text(f"#!/bin/sh\n{body}\n", encoding="utf-8")
    path.chmod(0o755)


class Project(unittest.TestCase):
    """A bare directory with the bundled preset helpers and only the tools a test puts on PATH."""

    def setUp(self):
        self.root = support.mkdtemp(prefix="ravdo-format-check-")
        (self.root / ".ravdo").mkdir()
        (self.root / ".ravdo" / "presets").symlink_to(presets.PRESET_DIR)
        self.bin = support.mkdtemp(prefix="ravdo-bin-")
        for name in SYSTEM_TOOLS:
            (self.bin / name).symlink_to(shutil.which(name))

    def write(self, name: str, text: str = "") -> None:
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def sh(self, command: str, **env) -> subprocess.CompletedProcess:
        base = {k: v for k, v in os.environ.items() if not k.endswith("_TOOL_DRY")}
        return subprocess.run(
            [str(self.bin / "sh"), "-c", command],
            cwd=self.root,
            env={**base, "PATH": str(self.bin), **env},
            capture_output=True,
            text=True,
            check=False,
        )


class PresetValuesTest(unittest.TestCase):
    def test_every_preset_with_a_formatter_sets_format_check_or_gates_it_with_lint(self):
        for name in presets.names():
            with self.subTest(name):
                commands = presets.load(name).config.get("commands", {})
                self.assertEqual(commands.get("format_check"), FORMAT_CHECK.get(name))


class MissingFormatterTest(Project):
    """A formatter that is not there ends `format_check` exactly as it ends `format`."""

    def assert_same_exit(self, name: str, expected: int):
        commands = presets.load(name).config["commands"]
        formatted = self.sh(commands["format"])
        checked = self.sh(commands["format_check"])
        self.assertEqual((formatted.returncode, checked.returncode), (expected, expected))

    def test_go_without_gofmt_fails(self):
        self.assert_same_exit("go", 127)

    def test_rust_without_cargo_fails(self):
        self.assert_same_exit("rust", 127)

    def test_godot_without_gdformat_or_uvx_fails(self):
        self.write("main.gd")
        self.assert_same_exit("godot", 127)

    def test_python_with_ruff_configured_but_missing_fails(self):
        self.write("ruff.toml")
        self.assert_same_exit("python", 127)

    def test_python_without_ruff_skips(self):
        self.assert_same_exit("python", 0)

    def test_node_with_prettier_configured_but_no_npm_fails(self):
        self.write("package.json", json.dumps({"prettier": {}}))
        self.assert_same_exit("node", 127)

    def test_node_without_a_formatter_skips(self):
        self.write("package.json", "{}")
        self.assert_same_exit("node", 0)


class GoFormatCheckTest(Project):
    def check(self, gofmt: str) -> subprocess.CompletedProcess:
        fake(self.bin, "gofmt", gofmt)
        return self.sh(FORMAT_CHECK["go"])

    def test_listed_files_fail_although_gofmt_exits_zero(self):
        done = self.check('[ "$*" = "-l ." ] || exit 9\necho cmd/main.go')
        self.assertEqual(done.returncode, 1)
        self.assertIn("cmd/main.go", done.stdout)

    def test_no_listed_files_pass(self):
        self.assertEqual(self.check("exit 0").returncode, 0)

    def test_a_gofmt_error_keeps_its_status(self):
        self.assertEqual(self.check("exit 2").returncode, 2)


class NodeFormatCheckTest(Project):
    def dry(self, package: dict, tool: str = "format-check"):
        self.write("package.json", json.dumps(package))
        return self.sh(f"sh .ravdo/presets/node/node-tool {tool}", NODE_TOOL_DRY="1")

    def test_a_format_check_script_wins(self):
        done = self.dry({"scripts": {"format": "x", "format:check": "y"}, "prettier": {}})
        self.assertEqual(done.stdout.strip(), "npm run format:check")

    def test_configured_prettier_checks_the_projects_own_files(self):
        done = self.dry({"prettier": {}})
        self.assertEqual(done.stdout.strip(), f"npm exec -- prettier --check {PRETTIER_PATHS}")

    def test_format_writes_the_same_files_the_check_reads(self):
        done = self.dry({"prettier": {}}, "format")
        self.assertEqual(done.stdout.strip(), f"npm exec -- prettier --write {PRETTIER_PATHS}")

    def test_the_plain_prettier_format_script_is_checked(self):
        for script in ("prettier --write .", "prettier . --write", "prettier -w ."):
            with self.subTest(script):
                done = self.dry({"scripts": {"format": script}})
                # --no: `npm run format` installs nothing, so neither may its check form.
                self.assertEqual(
                    done.stdout.strip(), f"npm exec --no -- prettier --check {PRETTIER_PATHS}"
                )

    def test_a_plain_prettier_script_under_bun_skips_rather_than_auto_install(self):
        self.write("bun.lock")
        done = self.dry({"scripts": {"format": "prettier --write ."}})
        self.assertEqual((done.returncode, done.stdout), (0, ""))
        self.assertIn("format:check", done.stderr)

    def test_another_format_script_is_never_run_and_skips_with_the_way_out(self):
        done = self.dry({"scripts": {"format": "prettier --write src"}, "prettier": {}})
        self.assertEqual((done.returncode, done.stdout), (0, ""))
        self.assertIn("format:check", done.stderr)


class NodePlainScriptTest(Project):
    """RV-357: a script that is just prettier over "." gets the helper's exclusions appended."""

    excluded = PRETTIER_PATHS.removeprefix(". ")

    def dry(self, scripts: dict, command: str) -> str:
        self.write("package.json", json.dumps({"scripts": scripts}))
        done = self.sh(f"sh .ravdo/presets/node/node-tool {command}", NODE_TOOL_DRY="1")
        return done.stdout.strip()

    def test_a_plain_format_script_leaves_ravdo_out(self):
        for script in ("prettier --write .", "prettier . --write", "prettier -w ."):
            with self.subTest(script):
                self.assertEqual(
                    self.dry({"format": script}, "format"), f"npm run format -- {self.excluded}"
                )

    def test_a_plain_format_check_script_reads_the_same_files(self):
        for script in ("prettier --check .", "prettier . --check", "prettier -c ."):
            with self.subTest(script):
                self.assertEqual(
                    self.dry({"format:check": script}, "format-check"),
                    f"npm run format:check -- {self.excluded}",
                )

    def test_the_callers_arguments_follow_the_exclusions(self):
        self.assertEqual(
            self.dry({"format": "prettier --write ."}, "format extra.js"),
            f"npm run format -- {self.excluded} extra.js",
        )

    def test_the_other_package_managers_take_the_exclusions_without_a_separator(self):
        for lock, pm in (("pnpm-lock.yaml", "pnpm"), ("yarn.lock", "yarn"), ("bun.lock", "bun")):
            with self.subTest(pm):
                self.write(lock)
                self.assertEqual(
                    self.dry({"format": "prettier --write ."}, "format"),
                    f"{pm} run format {self.excluded}",
                )
            (self.root / lock).unlink()

    def test_other_scripts_run_as_written(self):
        for script in ("prettier --write src", "prettier --write . && eslint --fix ."):
            with self.subTest(script):
                self.assertEqual(self.dry({"format": script}, "format"), "npm run format")
                self.assertEqual(
                    self.dry({"format:check": script}, "format-check"), "npm run format:check"
                )


class PythonFormatCheckTest(Project):
    def test_ruff_leaves_ravdo_out_of_format_and_format_check(self):
        self.write("ruff.toml")
        for tool, flags in (("format", ""), ("format-check", " --check")):
            with self.subTest(tool):
                done = self.sh(f"sh .ravdo/presets/python/python-tool {tool}", PYTHON_TOOL_DRY="1")
                self.assertEqual(done.stdout.strip(), f"ruff format{flags} {RUFF_EXCLUDE}")

    def test_format_check_is_locked_and_reports_an_unused_lockfile(self):
        self.write("ruff.toml")
        self.write("uv.lock")
        command = "sh .ravdo/presets/python/python-tool format-check"
        locked = self.sh(command, PYTHON_TOOL_DRY="1")
        self.assertTrue(locked.stdout.startswith("uv run --locked ruff format --check "))
        fake(self.bin, "ruff", "exit 0")
        without_uv = self.sh(command)
        self.assertEqual(without_uv.returncode, 0)
        self.assertIn("uv.lock was not used", without_uv.stderr)


class GodotFormatCheckTest(Project):
    def test_gdformat_checks_the_project_files_only(self):
        for name in ("main.gd", "addons/gdUnit4/a.gd", ".ravdo-plugins/x.txt"):
            self.write(name)
        fake(self.bin, "gdformat", 'echo "$@"')
        done = self.sh(FORMAT_CHECK["godot"])
        self.assertEqual(done.stdout.strip(), "--check ./main.gd")


# `ugly` stands for an unformatted file. `ran` records that the tests started.
UGLY = 'if [ -f ugly ]; then echo "would reformat ugly"; exit 1; fi'
RAN = ": >ran"

STACKS = {
    "go": (
        {"go.mod": "module example.com/demo\n"},
        {
            "gofmt": "if [ -f ugly ]; then echo ugly; fi",
            "go": f'[ "$1" != test ] || {RAN}',
        },
    ),
    "rust": (
        {"Cargo.toml": '[package]\nname = "demo"\nversion = "0.1.0"\n'},
        {
            "cargo": 'case "$*" in\n'
            f'"fmt --all --check") {UGLY} ;;\n'
            f"test*) {RAN} ;;\n"
            "locate-project*) exit 1 ;;\n"
            "esac"
        },
    ),
    "python": (
        {
            "pyproject.toml": '[project]\nname = "demo"\nversion = "0"\n',
            "test_demo.py": "import pathlib\nimport unittest\n\n\n"
            "class Demo(unittest.TestCase):\n"
            "    def test_demo(self):\n"
            '        pathlib.Path("ran").touch()\n',
        },
        {"ruff": f'case "$*" in\n"format --check "*) {UGLY} ;;\nesac'},
    ),
    "node": (
        {"package.json": json.dumps({"scripts": {"test": "t"}, "prettier": {}})},
        {
            "npm": 'case "$*" in\n'
            f'"exec -- prettier --check "*) {UGLY} ;;\n'
            f'"run test") {RAN} ;;\n'
            "esac"
        },
    ),
    "godot": (
        {
            "project.godot": "",
            "main.gd": "extends Node\n",
            "addons/gdUnit4/bin/GdUnitCmdTool.gd": "extends SceneTree\n",
        },
        {
            "gdformat": f'if [ "$1" = --check ]; then {UGLY}; fi',
            "gdlint": "exit 0",
            "godot": f'case "$*" in *GdUnitCmdTool*) {RAN} ;; esac',
        },
    ),
    "rails": (
        {"Gemfile": "", "Gemfile.lock": "    rubocop (1.0.0)\n"},
        {"bundle": f'case "$*" in\n"exec rubocop") {UGLY} ;;\n"exec rails test") {RAN} ;;\nesac'},
    ),
}


@support.slow
class FreshProjectTest(InstallTestCase):
    """RV-353 AC 1: a fresh install of each preset with a formatter."""

    def assert_check_stops_on_an_unformatted_file(self, stack: str, gate: str):
        files, tools = STACKS[stack]
        target = self.box.base / stack
        for name, text in files.items():
            (target / name).parent.mkdir(parents=True, exist_ok=True)
            (target / name).write_text(text, encoding="utf-8")
        self.install_ok(target, "--yes", "--allow-dirty", "--preset", stack)
        bindir = self.box.base / "bin"
        bindir.mkdir()
        for name, body in tools.items():
            fake(bindir, name, body)
        self.box.env["PATH"] = f"{bindir}{os.pathsep}{self.box.env['PATH']}"

        (target / "ugly").touch()
        done = self.box.ravdo(target, "check")
        self.assertNotEqual(done.returncode, 0, done.stdout)
        self.assertIn(f"FAILED: {gate}", done.stdout)
        self.assertIn("not run: test", done.stdout)
        self.assertFalse((target / "ran").exists())

        (target / "ugly").unlink()
        done = self.box.ravdo(target, "check")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertTrue((target / "ran").exists())

    def test_go(self):
        self.assert_check_stops_on_an_unformatted_file("go", "format_check")

    def test_godot(self):
        self.assert_check_stops_on_an_unformatted_file("godot", "format_check")

    def test_node(self):
        self.assert_check_stops_on_an_unformatted_file("node", "format_check")

    def test_python(self):
        self.assert_check_stops_on_an_unformatted_file("python", "format_check")

    def test_rails_through_lint(self):
        self.assert_check_stops_on_an_unformatted_file("rails", "lint")

    def test_rust(self):
        self.assert_check_stops_on_an_unformatted_file("rust", "format_check")


@support.slow
class NodeFormatLeavesRavdoTest(InstallTestCase):
    """RV-357 AC 1: `ravdo format` in a new node project with a plain prettier script."""

    def test_format_changes_no_file_under_ravdo(self):
        target = self.box.base / "node"
        target.mkdir()
        scripts = {"format": "prettier --write ."}
        (target / "package.json").write_text(json.dumps({"scripts": scripts}), encoding="utf-8")
        (target / "app.js").write_text("ugly\n", encoding="utf-8")
        self.install_ok(target, "--yes", "--allow-dirty", "--preset", "node")
        bindir = self.box.base / "bin"
        bindir.mkdir()
        # Stands for `prettier --write .`: rewrites .ravdo/ too unless a pattern leaves it out.
        fake(
            bindir,
            "npm",
            '[ "$1 $2" = "run format" ] || exit 9\n'
            "echo formatted >app.js\n"
            'case " $* " in\n'
            "*' !.ravdo/** '*) ;;\n"
            "*) find .ravdo -name '*.md' | while read -r f; do echo formatted >>\"$f\"; done ;;\n"
            "esac",
        )
        self.box.env["PATH"] = f"{bindir}{os.pathsep}{self.box.env['PATH']}"

        def contents() -> dict:
            return {path: path.read_bytes() for path in (target / ".ravdo").rglob("*.md")}

        before = contents()
        self.assertTrue(before)
        done = self.box.ravdo(target, "format")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertEqual((target / "app.js").read_text(encoding="utf-8"), "formatted\n")
        self.assertEqual(contents(), before)


if __name__ == "__main__":
    unittest.main()
