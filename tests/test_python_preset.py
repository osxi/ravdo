"""PRE-004: the Python CLI preset installs into a pyproject fixture and its helper detects tools."""

import os
import shutil
import subprocess
import tomllib

import support
from test_install import InstallTestCase

HELPER = support.REPO / "framework" / "presets" / "python" / "python-tool"


class PythonPresetTest(InstallTestCase):
    def test_fixture_installs_with_helper_commands(self):
        target = self.box.base / "python"
        shutil.copytree(support.REPO / "tests" / "fixtures" / "presets" / "python", target)
        done = self.install_ok(target, "--yes", "--allow-dirty")
        text = (target / "ravdo.toml").read_text()
        data = tomllib.loads(text)
        self.assertEqual(data["project"]["stack"], "python")
        self.assertIn("# Preset: python", text)
        tool = "sh .ravdo/presets/python/python-tool"
        for name in ("format", "lint", "test", "run", "shot"):
            self.assertTrue(data["commands"][name].startswith(f"{tool} {name}"), name)
        self.assertTrue((target / ".ravdo" / "presets" / "python" / "python-tool").is_file())
        self.assertNotIn("no preset for stack", done.stderr)
        config = self.box.ravdo(target, "config", "--json")
        self.assertIn("python-tool", config.stdout)


class PythonToolTest(InstallTestCase):
    def bin_dir(self, *tools):
        """A PATH folder holding only the named tools (plus grep, which the helper needs)."""
        folder = self.box.base / f"bin-{len(list(self.box.base.iterdir()))}"
        folder.mkdir()
        for name in (*tools, "grep"):
            found = shutil.which(name)
            if found:
                (folder / name).symlink_to(found)
            else:  # a stand-in for a tool this machine lacks (ruff)
                (folder / name).write_text("#!/bin/sh\n")
                (folder / name).chmod(0o755)
        return folder

    def detect_only(self, files, word, *tools):
        root = self.box.base / f"only-{word}-{len(list(self.box.base.iterdir()))}"
        root.mkdir()
        for name, body in files.items():
            (root / name).write_text(body)
        env = {"PATH": str(self.bin_dir(*tools)), "PYTHON_TOOL_DRY": "1"}
        return subprocess.run(
            [shutil.which("sh"), str(HELPER), word],
            cwd=root,
            env=env,
            capture_output=True,
            text=True,
        )

    def detect(self, files, word):
        root = self.box.base / f"proj-{word}-{len(files)}-{len(list(self.box.base.iterdir()))}"
        root.mkdir()
        for name, body in files.items():
            (root / name).write_text(body)
        env = {**os.environ, "PYTHON_TOOL_DRY": "1"}
        out = subprocess.run(
            ["sh", str(HELPER), word], cwd=root, env=env, capture_output=True, text=True
        )
        self.assertEqual(out.returncode, 0, out.stderr)
        return out.stdout.strip()

    def test_pytest_detected_from_config(self):
        files = {"pyproject.toml": "[tool.pytest.ini_options]\n"}
        self.assertIn("pytest", self.detect(files, "test"))

    def test_unittest_is_the_fallback(self):
        out = self.detect({"pyproject.toml": "[project]\n"}, "test")
        self.assertTrue(out.endswith("budget_runner.py unittest"), out)

    def test_uv_lock_selects_uv_run(self):
        files = {"pyproject.toml": "[project]\n[tool.ruff]\n", "uv.lock": ""}
        self.assertEqual(
            self.detect(files, "lint"),
            "uv run --locked ruff check --config extend-exclude=['.ravdo']",
        )

    def test_ruff_is_the_linter(self):
        # Configured in pyproject, so the test does not depend on a ruff on this machine's PATH.
        files = {"pyproject.toml": "[project]\n[tool.ruff]\n"}
        self.assertIn("ruff check", self.detect(files, "lint"))
        self.assertIn("ruff format", self.detect(files, "format"))

    def test_python3_is_used_when_python_is_absent(self):
        out = self.detect_only({"pyproject.toml": "[project]\n"}, "test", "python3")
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertTrue(out.stdout.startswith("python3 "), out.stdout)

    def test_uv_keeps_uv_run_python(self):
        files = {"pyproject.toml": "[project]\n", "uv.lock": ""}
        out = self.detect(files, "test")
        self.assertTrue(out.startswith("uv run --locked python "), out)
        self.assertTrue(out.endswith("budget_runner.py unittest"), out)

    def test_python_is_the_fallback_interpreter(self):
        out = self.detect_only({"pyproject.toml": "[project]\n"}, "test", "python")
        self.assertTrue(out.stdout.startswith("python "), out.stdout)

    def test_unconfigured_ruff_is_skipped(self):
        for word in ("lint", "format"):
            out = self.detect_only({"pyproject.toml": "[project]\n"}, word, "python3")
            self.assertEqual(out.returncode, 0, out.stderr)
            self.assertEqual(out.stdout, "")
            self.assertIn(
                "python-tool: ruff not configured; lint skipped".replace("lint", word), out.stderr
            )

    def test_ruff_config_files_select_ruff_without_it_on_path(self):
        cases = ({"pyproject.toml": "[tool.ruff]\n"}, {"ruff.toml": ""}, {".ruff.toml": ""})
        for files in cases:
            out = self.detect_only(files, "lint", "python3")
            self.assertIn("ruff check", out.stdout, files)

    def test_ruff_on_path_selects_ruff(self):
        out = self.detect_only({"pyproject.toml": "[project]\n"}, "format", "python3", "ruff")
        self.assertEqual(out.stdout.strip(), "ruff format --config extend-exclude=['.ravdo']")
