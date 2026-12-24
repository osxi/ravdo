"""RV-378: a job that exits 0 and had nothing to run is named on the result line, not passed."""

import json
import os
import shlex
import shutil
import sys
import unittest
from unittest.mock import patch

import support
from ravdo import check
from test_check import project, run
from test_check_runner import make, runners

PRESETS = support.REPO / "framework" / "presets"
BARE = '{"name": "demo", "version": "1.0.0"}\n'
NOTE = "ravdo-skip: not configured: demo-tool: no linter"


def commands(preset: str, **jobs: str) -> str:
    """A [commands] table that sends each job to the preset's wrapper.

    $PRESETS stands for its folder: the privacy scan refuses a home path in ravdo.toml.
    """
    tool = f"sh $PRESETS/{preset}/{preset}-tool"
    lines = [f'{job} = "{tool} {word}"' for job, word in jobs.items()]
    return "\n".join(["[commands]", *lines]) + "\n"


class PresetSkips(unittest.TestCase):
    def setUp(self):
        # Only these tools on PATH, so a ruff or gdlint of this machine is never found.
        self.bin = support.mkdtemp()
        for name in ("sh", "git", "grep", "find", "tr", "xargs"):
            (self.bin / name).symlink_to(shutil.which(name))
        self.tool("python3", f'exec {shlex.quote(sys.executable)} "$@"')
        patcher = patch.dict(os.environ, {"PATH": str(self.bin), "PRESETS": str(PRESETS)})
        patcher.start()
        self.addCleanup(patcher.stop)

    def tool(self, name: str, body: str) -> None:
        (self.bin / name).write_text(f"#!/bin/sh\n{body}\n")
        (self.bin / name).chmod(0o755)

    def check(self, toml: str, files: dict[str, str]) -> tuple[int, str]:
        cfg = project(toml)
        for name, body in files.items():
            (cfg.root / name).write_text(body)
        return run(cfg)

    def assert_line(self, out: str, verdict: str) -> None:
        self.assertNotIn("All checks passed.", out)
        self.assertRegex(out.splitlines()[-1], rf"^{verdict} \(\d+s\)$")

    def test_a_bare_node_project_names_all_three_jobs(self):
        toml = commands("node", format_check="format-check", lint="lint", test="test")
        rc, out = self.check(toml, {"package.json": BARE})
        self.assertEqual(rc, 0, out)
        self.assert_line(out, r"Checks passed; not configured: format_check, lint, test\.")
        self.assertIn("skip    test (not configured: node-tool: no test configured", out)
        self.assertNotIn("ok      ", out)

    def test_a_node_format_script_that_is_not_checked_is_named(self):
        package = json.dumps({"scripts": {"format": "biome format --write", "lint": "x"}})
        self.tool("npm", "echo linted")
        toml = commands("node", format_check="format-check", lint="lint")
        rc, out = self.check(toml + 'test = "true"\n', {"package.json": package})
        self.assertEqual(rc, 0, out)
        self.assert_line(out, r"Checks passed; not configured: format_check\.")
        self.assertIn("add a format:check script", out)
        self.assertIn("ok      lint", out)

    def test_python_without_ruff_names_format_check_and_lint(self):
        toml = commands("python", format_check="format-check", lint="lint") + 'test = "true"\n'
        rc, out = self.check(toml, {"pyproject.toml": "[project]\n"})
        self.assertEqual(rc, 0, out)
        self.assert_line(out, r"Checks passed; not configured: format_check, lint\.")

    def test_rails_without_rubocop_names_lint(self):
        toml = commands("rails", lint="lint") + 'test = "true"\n'
        rc, out = self.check(toml, {"Gemfile": ""})
        self.assertEqual(rc, 0, out)
        self.assert_line(out, r"Checks passed; not configured: lint\.")

    def test_godot_without_scripts_names_format_check_and_lint(self):
        toml = commands("godot", format_check="format-check", lint="lint") + 'test = "true"\n'
        rc, out = self.check(toml, {"project.godot": ""})
        self.assertEqual(rc, 0, out)
        self.assert_line(out, r"Checks passed; nothing to check: format_check, lint\.")

    def test_the_real_tool_behind_a_wrapper_still_fails_the_check(self):
        # The wrapper execs the tool: neither its exit status nor the skip line hides a failure.
        package = json.dumps({"scripts": {"lint": "x", "test": "x"}})
        toml = commands("node", lint="lint", test="test")
        for code in (1, 2, 5, 77, 100):
            with self.subTest(code=code):
                self.tool("npm", f"echo '{NOTE}'\nexit {code}")
                rc, out = self.check(toml, {"package.json": package})
                self.assertEqual(rc, 1, out)
                self.assertIn("FAILED: lint", out)
                self.assertNotIn("Checks passed", out)
                self.assertNotIn("skip    lint", out)


class SkipLine(unittest.TestCase):
    def test_every_runner_reports_a_skip(self):
        for label, spec in runners().items():
            with self.subTest(runner=label):
                rc, out = run(make(spec, f'lint = "echo {NOTE} >&2"\ntest = "true"\n'))
                self.assertEqual(rc, 0, out)
                self.assertIn("skip    lint (not configured: demo-tool: no linter)", out)
                self.assertIn("Checks passed; not configured: lint. (", out.splitlines()[-1])
                self.assertNotIn("All checks passed.", out)

    def test_other_reasons_are_grouped_after_an_unset_command(self):
        cfg = make(
            "shell",
            f'lint = "echo {NOTE}"\ntest = "echo ravdo-skip: no tests ran: demo-tool: none"\n',
            'jobs = ["audit", "lint", "test"]',
        )
        rc, out = run(cfg)
        self.assertEqual(rc, 0, out)
        self.assertIn(
            "Checks passed; not configured: audit, lint; no tests ran: test. (",
            out.splitlines()[-1],
        )

    def test_only_the_last_line_of_the_log_counts(self):
        # A test suite may run a wrapper and print its skip line among its own output.
        cases = {
            f"echo {NOTE}; echo 3 tests passed": "All checks passed.",
            f"echo see {NOTE}": "All checks passed.",
            f"echo uv is not on PATH; echo {NOTE}; echo": "Checks passed; not configured: test.",
        }
        for command, verdict in cases.items():
            with self.subTest(command=command):
                rc, out = run(project(f'[commands]\nlint = "true"\ntest = "{command}"\n'))
                self.assertEqual(rc, 0, out)
                self.assertIn(verdict, out.splitlines()[-1])

    def test_a_project_root_behind_a_symlink_still_reports_a_skip(self):
        root, link = support.mkdtemp(), support.mkdtemp() / "link"
        (root / "lint.log").write_text(f"{NOTE}\n")
        link.symlink_to(root)
        note = check.skip_note(link, {"rc": 0, "log": "lint.log"})
        self.assertEqual(note, ("not configured", "demo-tool: no linter"))

    def test_a_long_log_and_bytes_that_are_not_text_are_read(self):
        noise = "head -c 20000 /dev/zero; printf '\\\\377\\\\n'"
        rc, out = run(project(f'[commands]\nlint = "{noise}; echo {NOTE}"\ntest = "{noise}"\n'))
        self.assertEqual(rc, 0, out)
        self.assertIn("Checks passed; not configured: lint. (", out.splitlines()[-1])


if __name__ == "__main__":
    unittest.main()
