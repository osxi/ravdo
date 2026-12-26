"""Preset adapter profile (RV-67): describe, selection, conformance, init and doctor."""

import contextlib
import io
import os
import tomllib
import unittest
from pathlib import Path
from unittest.mock import patch

import support
from ravdo import adapter, config, dispatch, doctor, init, plugins, preset_conformance, presets
from test_install import InstallTestCase
from test_presets import SYNTHETIC

FIXTURE = support.REPO / "tests/fixtures/ravdo-preset-synthetic"
BUNDLED = plugins.BUNDLED / "ravdo-preset-toml"


def project(text: str = '[project]\nname = "synthetic"\n') -> config.Config:
    root = support.mkdtemp(prefix="ravdo-preset-profile-")
    (root / "ravdo.toml").write_text(text, encoding="utf-8")
    return config.load(root)


def variant(old: str, new: str) -> Path:
    """A copy of the synthetic fixture with one change, to prove the suite catches it."""
    text = FIXTURE.read_text(encoding="utf-8")
    assert old in text, old
    path = support.mkdtemp(prefix="ravdo-preset-broken-") / "ravdo-preset-broken"
    path.write_text(text.replace(old, new), encoding="utf-8")
    path.chmod(0o755)
    return path


def failed(results) -> list:
    return [r for r in results if not r[1]]


class BundledAdapterTest(unittest.TestCase):
    def setUp(self):
        self.cfg = project()

    def test_bundled_plugin_and_fixture_are_executable(self):
        self.assertTrue(plugins.executable(BUNDLED))
        self.assertTrue(plugins.executable(FIXTURE))

    def test_in_process_and_executable_results_are_identical_for_every_name(self):
        inline = presets.PresetAdapter(self.cfg, "toml", BUNDLED, in_process=True)
        external = presets.PresetAdapter(self.cfg, "toml", BUNDLED)
        self.assertEqual(inline.capabilities(), external.capabilities())
        self.assertEqual(inline.capabilities()["presets"], presets.names())
        for name in presets.names():
            with self.subTest(name):
                payload = {"name": name}
                self.assertEqual(
                    inline.call("describe", payload=payload),
                    external.call("describe", payload=payload),
                )

    def test_bundled_describe_matches_the_toml_file(self):
        for name in presets.names():
            with self.subTest(name):
                data = tomllib.loads((presets.PRESET_DIR / f"{name}.toml").read_text())
                described = presets.load(name)
                self.assertEqual(described.name, name)
                self.assertEqual(described.config, {k: v for k, v in data.items() if k != "preset"})


class SelectionTest(unittest.TestCase):
    def setUp(self):
        self.cfg = project()

    def test_a_bundled_name_is_served_in_process_by_the_toml_adapter(self):
        choice = presets.locate("generic", self.cfg)
        self.assertIsNone(choice.file)
        self.assertTrue(choice.adapter.in_process)
        self.assertEqual(choice.adapter.path, BUNDLED)
        self.assertEqual(choice.name, "generic")

    def test_a_toml_path_is_a_preset_file(self):
        path = support.mkdtemp() / "widgets.toml"
        path.write_text(SYNTHETIC, encoding="utf-8")
        choice = presets.locate(str(path), self.cfg)
        self.assertEqual(choice.file, path)
        self.assertIsNone(choice.adapter)

    def test_another_path_is_an_executable_asked_for_its_first_listed_preset(self):
        preset = presets.load(str(FIXTURE), self.cfg.root)
        self.assertEqual(preset.name, "synthetic")
        self.assertEqual(preset.config["commands"]["test"], "widgettest")
        self.assertIn("Keep the widgets tidy.", preset.rules())

    def test_project_plugin_dir_comes_before_bundled_and_path_after(self):
        plugin = self.cfg.root / ".ravdo-plugins" / "ravdo-preset-generic"
        plugin.parent.mkdir()
        plugin.write_text(
            FIXTURE.read_text().replace('"synthetic-lite"', '"generic"'), encoding="utf-8"
        )
        plugin.chmod(0o755)
        choice = presets.locate("generic", self.cfg)
        self.assertEqual(choice.adapter.path, plugin)
        self.assertFalse(choice.adapter.in_process)
        self.assertEqual(presets.load("generic", self.cfg.root).description[:8], "A made-u")
        bindir = support.mkdtemp()
        onpath = bindir / "ravdo-preset-synthetic-lite"
        onpath.write_text(FIXTURE.read_text(), encoding="utf-8")
        onpath.chmod(0o755)
        with patch.dict(os.environ, {"PATH": f"{bindir}{os.pathsep}{os.environ['PATH']}"}):
            self.assertEqual(presets.load("synthetic-lite", self.cfg.root).name, "synthetic-lite")

    def test_missing_selections_fail_without_fallback(self):
        for ref in ("cobol", "./missing/ravdo-preset-x", "toml", "../escape"):
            with self.subTest(ref), self.assertRaises(presets.PresetError):
                presets.load(ref, self.cfg.root)

    def test_a_name_the_adapter_does_not_list_is_refused(self):
        found = presets.PresetAdapter(self.cfg, "synthetic", FIXTURE)
        with self.assertRaisesRegex(presets.PresetError, "not-listed"):
            presets.describe(found, "not-listed")


class HostValidationTest(unittest.TestCase):
    def setUp(self):
        self.cfg = project()
        self.found = presets.PresetAdapter(self.cfg, "synthetic", FIXTURE)
        self.found.capabilities()

    def refuse(self, result, pattern):
        with (
            patch.object(self.found, "exchange", return_value=(0, result)),
            self.assertRaisesRegex(presets.PresetError, pattern),
        ):
            presets.describe(self.found, "synthetic")

    def test_invalid_describe_results_are_preset_errors(self):
        meta = {"name": "synthetic"}
        self.refuse({"config": {}}, "preset")
        self.refuse({"preset": meta, "config": []}, "config")
        self.refuse({"preset": {"name": "other"}, "config": {}}, "other")
        self.refuse({"preset": {}, "config": {}}, "name")
        self.refuse({"preset": meta, "config": {"preset": {"name": "x"}}}, "preset")
        self.refuse({"preset": meta, "config": {"commands": {"test": ""}}}, "commands.test")
        self.refuse({"preset": meta, "config": {"project": {"name": "x"}}}, "project.name")
        self.refuse({"preset": meta, "config": {"nope": {"x": 1}}}, "nope")

    def test_unknown_result_fields_are_ignored(self):
        result = {"preset": {"name": "synthetic"}, "config": {}, "licenses": []}
        with patch.object(self.found, "exchange", return_value=(0, result)):
            self.assertEqual(presets.describe(self.found, "synthetic").name, "synthetic")

    def test_capabilities_must_list_simple_preset_names(self):
        good = {"protocol": 1, "name": "synthetic", "verbs": list(presets.VERBS)}
        for presets_field in (None, [], "synthetic", [1], ["a/b"], ["has space"]):
            caps = dict(good) if presets_field is None else {**good, "presets": presets_field}
            self.found._capabilities = None
            with (
                self.subTest(presets_field=presets_field),
                patch.object(self.found, "exchange", return_value=(0, caps)),
                self.assertRaises(presets.PresetError),
            ):
                presets.describe(self.found)

    def test_adapter_failure_becomes_a_preset_error(self):
        with (
            patch.object(self.found, "exchange", return_value=(1, {"error": "synthetic failure"})),
            self.assertRaisesRegex(presets.PresetError, "synthetic failure"),
        ):
            presets.describe(self.found, "synthetic")

    def test_a_preset_name_must_be_simple(self):
        self.assertTrue(presets.problems({"preset": {"name": "a/b"}}))
        self.assertTrue(presets.problems({"preset": {"name": "has space"}}))
        self.assertEqual(presets.problems({"preset": {"name": "godot-4.x"}}), [])


class ConformanceTest(unittest.TestCase):
    def setUp(self):
        self.cfg = project()

    def test_bundled_toml_and_byo_pass_the_suite(self):
        toml_file = support.mkdtemp() / "synthetic.toml"
        toml_file.write_text(SYNTHETIC, encoding="utf-8")
        for ref in (*presets.names(), str(BUNDLED), str(FIXTURE), str(toml_file)):
            with self.subTest(ref):
                results = preset_conformance.run(ref, self.cfg)
                self.assertEqual(failed(results), [])
                names = {name for name, _, _ in results}
                for check in (
                    "known keys",
                    "command values",
                    "merge order",
                    "project-file ownership",
                ):
                    self.assertIn(check, names)
        executable = {name for name, _, _ in preset_conformance.run(str(FIXTURE), self.cfg)}
        self.assertIn("unknown verb", executable)
        self.assertIn("describe changes nothing", executable)

    def test_suite_catches_broken_presets(self):
        cases = (
            ('"max_workers": 2', '"max_wrokers": 2', "known keys"),
            ('"widgettest"', '""', "command values"),
            ('"policy": {"max_workers": 2}', '"project": {"name": "Hijack"}', "known keys"),
            (
                "pass  # describe has no effects",
                '(ROOT / "leak.txt").write_text("x")',
                "describe changes nothing",
            ),
        )
        for old, new, check in cases:
            with self.subTest(check=check, new=new):
                bad = {n for n, ok, _ in preset_conformance.run(str(variant(old, new))) if not ok}
                self.assertIn(check, bad)

    def test_a_command_naming_a_missing_helper_fails_and_names_the_path(self):
        missing = ".ravdo/presets/synthetic/missing-tool"
        text = SYNTHETIC.replace('test = "widgettest"', f'test = "sh {missing} test"')
        broken = support.mkdtemp() / "synthetic.toml"
        broken.write_text(text, encoding="utf-8")
        results = preset_conformance.run(str(broken), self.cfg)
        bad = {name: detail for name, ok, detail in results if not ok}
        self.assertEqual(list(bad), ["helper files"])
        self.assertIn(missing, bad["helper files"])
        helper = broken.parent / "synthetic" / "missing-tool"
        helper.parent.mkdir()
        helper.write_text("echo ok\n", encoding="utf-8")
        self.assertEqual(failed(preset_conformance.run(str(broken), self.cfg)), [])
        bundled = {n: ok for n, ok, _ in preset_conformance.run("godot", self.cfg)}
        self.assertTrue(bundled["helper files"])
        self.assertCountEqual(
            preset_conformance.helpers({"commands": {"a": "sh .ravdo/presets/x/y z"}}),
            [(".ravdo/presets/x/y", "x/y")],
        )

    def test_suite_catches_a_broken_merge_order_and_a_rules_leak(self):
        def preset_wins(baseline, preset, answers):
            return config.merge(config.merge(baseline, answers), preset)

        original = init.apply_blocks

        def leaky(root, cfg, rules=""):
            existed = (root / "AGENTS.md").exists()
            changed = original(root, cfg, rules)
            if existed and rules:
                with (root / "AGENTS.md").open("a") as fh:
                    fh.write(rules)
            return changed

        for target, replacement, check in (
            ("compose", preset_wins, "merge order"),
            ("apply_blocks", leaky, "project-file ownership"),
        ):
            owner = presets if target == "compose" else init
            with self.subTest(check), patch.object(owner, target, replacement):
                bad = {n for n, ok, _ in preset_conformance.run(str(FIXTURE)) if not ok}
                self.assertEqual(bad, {check})

    def test_cli_runs_the_suite_and_defaults_to_the_selected_preset(self):
        def command(*args):
            with (
                contextlib.redirect_stdout(io.StringIO()) as out,
                contextlib.redirect_stderr(io.StringIO()) as err,
            ):
                rc = dispatch.dispatch("preset", list(args), self.cfg)
            return rc, out.getvalue(), err.getvalue()

        rc, out, err = command("conformance", str(FIXTURE))
        self.assertEqual(rc, 0, out + err)
        self.assertRegex(out, r"preset conformance: (\d+) of \1 passed")
        rc, out, _ = command("conformance")
        self.assertEqual(rc, 0, out)
        self.assertIn("preset generic", out)
        rc, _, err = command("conformance", "cobol")
        self.assertEqual(rc, 1)
        self.assertIn("cobol", err)
        self.assertEqual(command("nope")[0], 2)


class DoctorTest(unittest.TestCase):
    def report(self, cfg) -> str:
        with (
            patch.object(adapter.Adapter, "call", side_effect=AssertionError("adapter called")),
            patch.object(adapter.Adapter, "exchange", side_effect=AssertionError("adapter called")),
            contextlib.redirect_stdout(io.StringIO()) as out,
        ):
            doctor.backend_lines(cfg)
        return out.getvalue()

    def test_doctor_reports_the_selected_preset_without_calling_an_adapter(self):
        cfg = project(
            '# Preset: synthetic (defaults < preset < your answers).\n[project]\nname = "s"\n'
        )
        self.assertEqual(presets.selected(cfg), "synthetic")
        out = self.report(cfg)
        self.assertIn("presets: synthetic selected at init (bundled: ", out)

    def test_doctor_says_none_recorded_without_a_preset_header(self):
        out = self.report(project())
        self.assertIn("presets: none recorded (bundled: generic", out)


class InitWithAdapterTest(InstallTestCase):
    @support.slow
    def test_init_installs_a_byo_executable_preset_into_a_new_directory(self):
        target = self.box.base / "byo"
        self.install_ok(target, "--preset", str(FIXTURE))
        text = (target / "ravdo.toml").read_text()
        self.assertIn("# Preset: synthetic (", text)
        self.assertNotIn(str(FIXTURE.parent), text)
        data = tomllib.loads(text)
        self.assertEqual(data["commands"]["test"], "widgettest")
        self.assertEqual(data["check"]["extra"], {"smoke": "widget smoke"})
        self.assertIn("Keep the widgets tidy.", (target / "AGENTS.md").read_text())
        done = self.box.ravdo(target, "doctor")
        self.assertIn("presets: synthetic selected at init", done.stdout)
        done = self.box.ravdo(target, "preset", "conformance")
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertIn("unknown preset 'synthetic'", done.stderr)
        self.assertIn("pass its path", done.stderr)
        self.assertIn("ravdo preset conformance <path>", done.stderr)
        done = self.box.ravdo(target, "preset", "conformance", str(FIXTURE))
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertRegex(done.stdout, r"preset conformance: (\d+) of \1 passed")

    def test_a_failing_byo_executable_is_refused_before_any_write(self):
        for bad in (
            variant('"widgettest"', '""'),
            variant('return 0, {"protocol"', 'return 1, {"error": "synthetic", "protocol"'),
            variant("print(json.dumps(out))", 'print("not json")'),
        ):
            with self.subTest(bad=bad):
                target = self.box.base / "refused"
                done = self.box.install(target, "--preset", str(bad))
                self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
                self.assertIn("preset", done.stderr)
                self.assertFalse(target.exists())


if __name__ == "__main__":
    unittest.main()
