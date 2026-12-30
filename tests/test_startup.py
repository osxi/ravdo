"""What a command loads: only what it needs, everything when it must, and a clear error."""

import json
import os
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

import support

LIB = support.REPO / "framework" / "lib"
HEAVY = {"install", "launcher", "telemetry", "upgrade", "worker", "worker_finish", "workflow"}
EVERY = {
    ".".join(path.relative_to(LIB / "ravdo").with_suffix("").parts).removesuffix(".__init__")
    for path in (LIB / "ravdo").rglob("*.py")
} - {"__init__"}


def all_loaded(code: str, cwd: Path | None = None) -> set[str]:
    """Every module that a new Python has loaded after `code`."""
    script = (
        f"import json, sys\nsys.path.insert(0, {str(LIB)!r})\n{code}\n"
        "print(json.dumps(list(sys.modules)), file=sys.__stdout__)"
    )
    done = subprocess.run(
        [sys.executable, "-c", script], cwd=cwd, capture_output=True, text=True, check=False
    )
    assert done.returncode == 0, done.stderr
    return set(json.loads(done.stdout.splitlines()[-1]))


def loaded(code: str, cwd: Path | None = None) -> set[str]:
    """The ravdo modules that a new Python has loaded after `code`."""
    names = all_loaded(code, cwd)
    return {name.removeprefix("ravdo.") for name in names if name.startswith("ravdo.")}


def project() -> Path:
    root = support.mkdtemp()
    (root / "ravdo.toml").write_text('[project]\nname = "demo"\nprefix = "DM"\n')
    return root


class OnDemandTest(unittest.TestCase):
    def test_a_command_loads_only_what_it_uses(self):
        for args in (["version"], ["config", "--json"], ["hotspots"]):
            with self.subTest(args=args):
                names = loaded(f"from ravdo import cli\ncli.main({args!r})", project())
                self.assertEqual(names & HEAVY, set())

    def test_bundled_plugins_do_not_load_the_commands(self):
        for name in (
            "board_sdk",
            "launcher_headless",
            "launcher_herdr",
            "monitor_herdr",
            "monitor_headless",
            "notifier_stdout",
            "telemetry.store",
        ):
            with self.subTest(module=name):
                names = loaded(f"import ravdo.{name}")
                heavy = {"install", "upgrade", "worker", "board_conformance", "telemetry.report"}
                self.assertEqual(names & heavy, set())

    def test_a_command_that_outlives_its_files_loads_everything_first(self):
        """An upgrade, a workflow switch and a landed slice replace the framework that is running:
        a module loaded after that would be of another version."""
        for code in (
            "from ravdo import worker\nworker.main(cfg, [])",
            "from ravdo import workflow\nworkflow.main(cfg, ['internal'])",
            "from ravdo import upgrade\nupgrade.run_target = lambda *a: 0\n"
            "upgrade.hand_over(cfg, upgrade.parse(['--from', sys.argv[0]]))",
        ):
            with self.subTest(code=code):
                if "hand_over" in code:
                    source = str(support.REPO)
                    code = code.replace("sys.argv[0]", repr(source))
                    code = "from ravdo import upgrade as u\nu.installed = lambda root: {}\n" + code
                setup = "from pathlib import Path\nfrom ravdo import config\n"
                setup += "cfg = config.load(Path.cwd())\n"
                self.assertEqual(EVERY - loaded(setup + code, project()), set())

    def test_loading_everything_leaves_the_mock_library_out(self):
        """Only a conformance run uses it, and every upgrade and check would pay for the import."""
        names = all_loaded("from ravdo import modules\nmodules.load_all()")
        self.assertIn("ravdo.monitor_conformance", names)
        self.assertEqual(names & {"unittest.mock"}, set())


class BrokenModuleTest(unittest.TestCase):
    """One copy of the framework in which a module cannot be imported."""

    @classmethod
    def setUpClass(cls):
        cls.home = support.mkdtemp()
        cls.framework = cls.home / "framework"
        skip = shutil.ignore_patterns("__pycache__")
        shutil.copytree(support.REPO / "framework", cls.framework, ignore=skip)
        cls.lib = cls.framework / "lib" / "ravdo"

    def broken(self, name: str, text: str) -> None:
        path = self.lib / name
        good = path.read_text(encoding="utf-8")
        self.addCleanup(path.write_text, good, encoding="utf-8")
        path.write_text(text, encoding="utf-8")

    def ravdo(self, *args: str) -> subprocess.CompletedProcess:
        env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}
        return subprocess.run(
            [str(self.framework / "ravdo"), *args],
            cwd=project(),
            env=env,
            capture_output=True,
            text=True,
            check=False,
        )

    def test_the_command_that_needs_it_names_the_module_and_the_line(self):
        for text, why in (
            ("x = 1\nraise RuntimeError('synthetic')\n", "RuntimeError: synthetic"),
            ("x = 1\ndef broken(:\n", "SyntaxError"),
            ("import os\nimport ravdo_no_such_module\n", "ravdo_no_such_module"),
        ):
            with self.subTest(why=why):
                self.broken("hotspots.py", text)
                done = self.ravdo("hotspots")
                self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
                self.assertIn("ravdo: cannot load ravdo.hotspots", done.stderr)
                self.assertIn(why, done.stderr)
                self.assertIn("hotspots.py:2", done.stderr)
                self.assertNotIn("Traceback", done.stderr)

    def test_another_command_still_works(self):
        self.broken("hotspots.py", "raise RuntimeError('synthetic')\n")
        self.assertEqual(self.ravdo("version").returncode, 0)

    def test_check_fails_on_every_module_it_does_not_use_itself(self):
        self.broken("licensing_add.py", "raise RuntimeError('first')\n")
        self.broken("telemetry/suggest.py", "raise RuntimeError('second')\n")
        done = self.ravdo("check")
        self.assertEqual(done.returncode, 1, done.stdout)
        for name in ("licensing_add", "telemetry.suggest"):
            self.assertIn(f"cannot load ravdo.{name}", done.stderr)
        self.assertNotIn("Checks passed", done.stdout)


if __name__ == "__main__":
    unittest.main()
