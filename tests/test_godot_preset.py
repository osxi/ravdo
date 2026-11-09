"""PRE-002: the bundled Godot preset installs into a project.godot fixture and check runs it."""

import shutil
import stat
import tomllib

import support
from test_install import InstallTestCase

FAKE = '#!/bin/sh\necho "$(basename "$0") $*" >> "$FAKE_LOG"\n'
CATEGORIES = {"GP", "UX", "AR", "AU", "CT", "AC", "DS", "EN", "HU"}


class GodotPresetTest(InstallTestCase):
    def setUp(self):
        super().setUp()
        self.log = self.box.base / "calls.log"
        bin_dir = self.box.base / "fakebin"
        bin_dir.mkdir()
        for name in ("godot", "gdlint", "gdformat"):
            (bin_dir / name).write_text(FAKE)
            (bin_dir / name).chmod(stat.S_IRWXU)
        self.box.env["PATH"] = f"{bin_dir}:{self.box.env['PATH']}"
        self.box.env["FAKE_LOG"] = str(self.log)
        self.target = self.box.base / "godot"
        shutil.copytree(support.REPO / "tests" / "fixtures" / "presets" / "godot", self.target)
        vendored = self.target / "addons" / "gdUnit4"
        vendored.mkdir(parents=True)
        (vendored / "vendored.gd").write_text("extends Node\n")
        self.done = self.install_ok(self.target, "--yes", "--allow-dirty")
        self.data = tomllib.loads((self.target / "ravdo.toml").read_text())

    def calls(self):
        return self.log.read_text().splitlines() if self.log.exists() else []

    def test_installs_with_game_categories_and_playtest_debt(self):
        self.assertEqual(self.data["project"]["stack"], "godot")
        self.assertEqual(self.data["project"]["kind"], "game")
        self.assertIn("# Preset: godot", (self.target / "ravdo.toml").read_text())
        self.assertNotIn("no preset for stack", self.done.stderr)
        self.assertEqual(set(self.data["board"]["roadmap_categories"]), CATEGORIES)
        self.assertEqual(self.data["gates"]["debt_label"], "playtest-debt")
        for name in ("format", "lint", "test", "shot", "smoke", "run"):
            self.assertTrue(self.data["commands"][name], name)

    def test_rules_reach_agents_md(self):
        agents = (self.target / "AGENTS.md").read_text()
        for text in ("deterministic", "content as data", "playtest-debt"):
            self.assertIn(text, agents.lower())

    def test_check_runs_gdunit_headless_and_gdlint(self):
        check = self.box.ravdo(self.target, "check", "--jobs", "2")
        self.assertEqual(check.returncode, 0, check.stdout + check.stderr)
        self.assertIn("All checks passed.", check.stdout)
        calls = self.calls()
        tests = [c for c in calls if c.startswith("godot") and "GdUnitCmdTool.gd" in c]
        self.assertEqual(len(tests), 1, calls)
        self.assertIn("--headless", tests[0])
        lint = [c for c in calls if c.startswith("gdlint")]
        self.assertEqual(len(lint), 1, calls)
        self.assertIn("scripts/main.gd", lint[0])
        self.assertNotIn("addons", lint[0])
        self.assertNotIn(".ravdo", lint[0])

    def test_format_shot_and_smoke_use_the_wrapper(self):
        for command in ("format", "shot", "smoke"):
            done = self.box.ravdo(self.target, command)
            self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        calls = "\n".join(self.calls())
        self.assertIn("gdformat", calls)
        self.assertIn("scripts/main.gd", calls)
        self.assertNotIn("addons", calls)
        shot = next(c for c in self.calls() if "--write-movie" in c)
        self.assertIn("reports/", shot)
        self.assertNotIn("--headless", shot)
        self.assertTrue(any("--quit-after" in c and "--headless" in c for c in self.calls()))

    def test_godot_variable_picks_the_binary(self):
        other = self.box.base / "fakebin" / "godot4"
        other.write_text(FAKE)
        other.chmod(stat.S_IRWXU)
        self.box.env["GODOT"] = "godot4"
        done = self.box.ravdo(self.target, "smoke")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertTrue(any(c.startswith("godot4 ") for c in self.calls()), self.calls())

    def test_failing_tests_fail_the_command(self):
        failing = self.box.base / "fakebin" / "godot"
        failing.write_text("#!/bin/sh\nexit 100\n")
        done = self.box.ravdo(self.target, "test")
        self.assertEqual(done.returncode, 100, done.stdout + done.stderr)
