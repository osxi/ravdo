"""RV-380: Python worktrees that share one virtual environment each run their own src/."""

import os
import shutil
import subprocess
import sys

from test_install import InstallTestCase

MANIFEST = '[project]\nname = "demo"\nversion = "0.1.0"\n'
TEST = """import unittest

import demo


class DemoTest(unittest.TestCase):
    def test_own_source(self):
        print("tested", demo.WHERE)
"""


class PythonWorktreesTest(InstallTestCase):
    def setUp(self):
        super().setUp()
        self.main = self.box.base / "main"
        self.install_copy(self.main, "--preset", "python", warm=False)
        self.write(self.main, "main")
        (self.main / "pyproject.toml").write_text(MANIFEST)
        (self.main / "test_demo.py").write_text(TEST)
        self.box.git(self.main, "add", "pyproject.toml", "test_demo.py", "src")
        self.box.git(self.main, "commit", "-q", "-m", "Demo")
        self.venv = self.use_venv("shared-env")

    def write(self, checkout, where):
        package = checkout / "src" / "demo"
        package.mkdir(parents=True, exist_ok=True)
        (package / "__init__.py").write_text(f'WHERE = "{where}"\n')
        (package / "__main__.py").write_text('import demo\n\nprint("ran", demo.WHERE)\n')

    def use_venv(self, name):
        """A virtual environment without pip, first on PATH: these projects install nothing."""
        venv = self.box.base / name
        subprocess.run([sys.executable, "-m", "venv", "--without-pip", str(venv)], check=True)
        self.box.env["PATH"] = f"{venv / 'bin'}{os.pathsep}{self.box.env['PATH']}"
        self.box.env.pop("PYTHONPATH", None)
        return venv

    def worktree(self, name):
        path = self.box.base / name
        self.box.git(self.main, "worktree", "add", "-q", "-b", name, str(path))
        self.write(path, name)
        return path

    def ok(self, done):
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        return done.stdout + done.stderr

    def setup_in(self, checkout):
        return self.ok(self.run_configured(checkout, "setup"))

    def linked(self, venv=None):
        """The folder the environment's one .pth file names."""
        (path,) = (venv or self.venv).glob("lib/*/site-packages/_ravdo_src_*.pth")
        return path.read_text().strip()

    def test_each_checkout_tests_its_own_source(self):
        first, second = self.worktree("first"), self.worktree("second")
        checkouts = {"main": self.main, "first": first, "second": second}
        for checkout in checkouts.values():
            self.ok(self.box.ravdo(checkout, "setup"))
        for name, checkout in checkouts.items():
            with self.subTest(name):
                self.assertIn(f"tested {name}\n", self.ok(self.box.ravdo(checkout, "test")))
        for path in (first, second):
            self.box.git(self.main, "worktree", "remove", "--force", str(path))
        self.assertIn("tested main\n", self.ok(self.box.ravdo(self.main, "test")))
        # Without python-tool, so the .pth file alone decides.
        bare = self.box.run(["python3", "-c", "import demo; print(demo.WHERE)"], self.box.base)
        self.assertEqual(self.ok(bare), "main\n")

    def test_setup_in_a_linked_worktree_leaves_a_shared_link_alone(self):
        self.setup_in(self.main)
        said = self.setup_in(self.worktree("first"))
        self.assertEqual(self.linked(), str(self.main / "src"))
        self.assertIn("belongs to another checkout", said)

    def test_setup_in_main_takes_the_link_from_a_worktree(self):
        first = self.worktree("first")
        self.setup_in(first)
        self.assertEqual(self.linked(), str(first / "src"))
        self.setup_in(self.main)
        self.assertEqual(self.linked(), str(self.main / "src"))

    def test_setup_in_a_worktree_replaces_a_link_to_a_removed_one(self):
        first, second = self.worktree("first"), self.worktree("second")
        self.setup_in(first)
        self.box.git(self.main, "worktree", "remove", "--force", str(first))
        self.setup_in(second)
        self.assertEqual(self.linked(), str(second / "src"))

    def test_a_worktree_with_its_own_environment_is_linked_there(self):
        self.setup_in(self.main)
        first = self.worktree("first")
        own = self.use_venv("own-env")
        self.setup_in(first)
        self.assertEqual(self.linked(own), str(first / "src"))
        self.assertEqual(self.linked(), str(self.main / "src"))

    def test_run_and_shot_use_the_checkouts_own_source(self):
        self.setup_in(self.main)
        first = self.worktree("first")
        self.box.env["PYTHON_CLI"] = "python3 -m demo"
        for command in ("run", "shot"):
            with self.subTest(command):
                self.assertIn("ran first\n", self.ok(self.run_configured(first, command)))

    def shown_path(self, checkout):
        self.box.env["PYTHON_CLI"] = "printenv PYTHONPATH"
        return self.run_configured(checkout, "run").stdout.strip()

    def test_an_existing_pythonpath_is_kept_behind_the_source(self):
        self.box.env["PYTHONPATH"] = "/synthetic/one:/synthetic/two"
        self.assertEqual(
            self.shown_path(self.main), f"{self.main / 'src'}:/synthetic/one:/synthetic/two"
        )

    def test_pythonpath_is_unchanged_without_a_src_layout(self):
        shutil.rmtree(self.main / "src")
        self.assertEqual(self.shown_path(self.main), "")

    def test_pythonpath_is_unchanged_under_uv(self):
        (self.main / "uv.lock").write_text("")
        stub = self.box.base / "uv-bin"
        stub.mkdir()
        (stub / "uv").write_text('#!/bin/sh\necho "uv path=[${PYTHONPATH:-}]"\n')
        (stub / "uv").chmod(0o755)
        self.box.env["PATH"] = f"{stub}{os.pathsep}{self.box.env['PATH']}"
        self.assertEqual(self.shown_path(self.main), "uv path=[]")
