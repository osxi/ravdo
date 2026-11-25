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
        self.assertIn("unittest discover", self.detect({"pyproject.toml": "[project]\n"}, "test"))

    def test_uv_lock_selects_uv_run(self):
        files = {"pyproject.toml": "[project]\n", "uv.lock": ""}
        self.assertTrue(self.detect(files, "lint").startswith("uv run "))

    def test_ruff_is_the_linter(self):
        self.assertIn("ruff check", self.detect({"pyproject.toml": "[project]\n"}, "lint"))
        self.assertIn("ruff format", self.detect({"pyproject.toml": "[project]\n"}, "format"))
