"""Presets (PRE-001): file format, loader, key validation, merge order and init integration."""

import shutil
import tomllib
import unittest

import support
from ravdo import config, presets, tomlwrite
from test_install import COMMITTED, InstallTestCase

SYNTHETIC = """
[preset]
name = "synthetic"
description = "A made-up stack for tests."
project_rules = "Keep the widgets tidy."
gate_wording = "A widget change needs a screenshot."

[commands]
format = "widgetfmt ."
lint = "widgetlint ."
test = "widgettest"
run = "widget run"

[check]
jobs = ["lint", "test", "smoke"]

[check.extra]
smoke = "widget smoke"

[board]
lanes = ["ui", "core"]

[board.roadmap_categories]
UI = "widgets"
EN = "engineering"

[hotspots.files]
"src/main.widget" = 400

[policy]
max_workers = 2
"""


def write(text: str, name: str = "synthetic.toml"):
    path = support.mkdtemp(prefix="ravdo-preset-") / name
    path.write_text(text, encoding="utf-8")
    return path


class BundledTest(unittest.TestCase):
    def test_generic_is_bundled_with_no_commands_and_en_hu_categories(self):
        self.assertIn("generic", presets.names())
        generic = presets.load("generic")
        self.assertEqual(generic.name, "generic")
        self.assertEqual(generic.config.get("commands", {}), {})
        self.assertEqual(generic.config["board"]["roadmap_categories"].keys(), {"EN", "HU"})

    def test_every_bundled_preset_validates(self):
        for name in presets.names():
            with self.subTest(name):
                path = presets.PRESET_DIR / f"{name}.toml"
                data = tomllib.loads(path.read_text(encoding="utf-8"))
                self.assertEqual(presets.problems(data), [])
                self.assertEqual(data["preset"]["name"], name)


class ValidationTest(unittest.TestCase):
    def test_the_synthetic_preset_is_valid(self):
        self.assertEqual(presets.problems(tomllib.loads(SYNTHETIC)), [])

    def test_unknown_table_and_key_are_named(self):
        out = presets.problems({"nope": {"x": 1}, "commands": {"fromat": "x"}})
        self.assertTrue(any("nope" in p for p in out), out)
        self.assertTrue(any("commands.fromat" in p for p in out), out)

    def test_empty_blank_or_non_string_commands_are_refused(self):
        for value in ("", "   ", 3, ["a"]):
            with self.subTest(value=value):
                out = presets.problems({"commands": {"test": value}})
                self.assertTrue(any("commands.test" in p for p in out), out)
        out = presets.problems({"check": {"extra": {"smoke": ""}}})
        self.assertTrue(any("check.extra.smoke" in p for p in out), out)

    def test_absent_commands_are_fine(self):
        self.assertEqual(presets.problems({"commands": {"test": "run-tests"}}), [])
        self.assertEqual(presets.problems({}), [])

    def test_setup_is_an_optional_command(self):
        self.assertEqual(presets.problems({"commands": {"setup": "widget install"}}), [])
        for value in ("", "   ", 3):
            with self.subTest(value=value):
                out = presets.problems({"commands": {"setup": value}})
                self.assertTrue(any("commands.setup: a command must be" in p for p in out), out)

    def test_a_preset_may_name_a_licenses_command(self):
        self.assertEqual(presets.problems({"commands": {"licenses": "widget licenses"}}), [])
        out = presets.problems({"commands": {"licenses": " "}})
        self.assertTrue(any("commands.licenses: a command must be" in p for p in out), out)
        self.assertIn("licenses", config.DEFAULTS["commands"])

    def test_new_optional_defaults_do_not_expand_preset_permissions(self):
        for table, key, value in (
            ("worker", "sandbox", "off"),
            ("worker", "sandbox_write", []),
            ("worker", "launcher", "custom"),
            ("worker", "monitor", "custom"),
            ("worker", "notifier", "custom"),
            ("release", "adapter", "custom"),
            ("project", "changelog", "CHANGES.md"),
            ("check", "changelog_guard", False),
            ("telemetry", "store", "custom"),
            ("telemetry", "branch_regex", "custom"),
            ("telemetry", "merge_subject", "custom"),
            ("telemetry", "done_subject", "custom"),
            ("telemetry", "fix_subject", "custom"),
        ):
            with self.subTest(key=f"{table}.{key}"):
                self.assertNotIn(f"{table}.{key}", presets.known_keys())
                self.assertTrue(presets.problems({table: {key: value}}))

    def test_values_must_match_the_default_type(self):
        for data in (
            {"check": {"jobs": "lint"}},
            {"check": {"timeout": "900"}},
            {"policy": {"max_workers": True}},
            {"board": {"lanes": [1]}},
            {"hotspots": {"files": {"a.py": "big"}}},
            {"board": {"roadmap_categories": {"UI": 3}}},
        ):
            with self.subTest(data=data):
                self.assertTrue(presets.problems(data), data)

    def test_keys_that_init_always_answers_are_refused(self):
        for table, key in (
            ("project", "name"),
            ("project", "kind"),
            ("board", "backend"),
            ("policy", "base_branch"),
            ("licensing", "mode"),
            ("ravdo", "mode"),
        ):
            with self.subTest(key=f"{table}.{key}"):
                out = presets.problems({table: {key: "x"}})
                self.assertTrue(any(f"{table}.{key}" in p and "answer" in p for p in out), out)

    def test_meta_keys_are_strings_and_known(self):
        self.assertEqual(presets.problems({"preset": {"description": "d"}}), [])
        self.assertTrue(presets.problems({"preset": {"description": 3}}))
        self.assertTrue(presets.problems({"preset": {"color": "red"}}))


class LoaderTest(unittest.TestCase):
    def test_loads_a_file_path_and_splits_meta_from_config(self):
        preset = presets.load(str(write(SYNTHETIC)))
        self.assertEqual(preset.name, "synthetic")
        self.assertEqual(preset.description, "A made-up stack for tests.")
        self.assertNotIn("preset", preset.config)
        self.assertEqual(preset.config["commands"]["test"], "widgettest")
        self.assertEqual(preset.config["board"]["lanes"], ["ui", "core"])
        self.assertIn("Keep the widgets tidy.", preset.rules())
        self.assertIn("A widget change needs a screenshot.", preset.rules())

    def test_rules_are_empty_when_the_preset_has_none(self):
        self.assertEqual(presets.load("generic").rules(), "")

    def test_unknown_name_and_missing_file_raise_with_the_known_names(self):
        with self.assertRaises(presets.PresetError) as ctx:
            presets.load("cobol")
        self.assertIn("generic", str(ctx.exception))
        with self.assertRaises(presets.PresetError):
            presets.load("/nonexistent/dir/x.toml")

    def test_invalid_preset_raises_every_problem(self):
        bad = write('[commands]\ntest = ""\nfromat = "x"\n', "bad.toml")
        with self.assertRaises(presets.PresetError) as ctx:
            presets.load(str(bad))
        self.assertIn("commands.test", str(ctx.exception))
        self.assertIn("commands.fromat", str(ctx.exception))

    def test_malformed_toml_raises_preset_error(self):
        with self.assertRaises(presets.PresetError):
            presets.load(str(write("[commands\n", "broken.toml")))

    def test_choose_defaults_to_the_stack_preset_else_generic(self):
        self.assertEqual(presets.choose("generic", None).name, "generic")
        self.assertEqual(presets.choose("cobol-less-stack", None).name, "generic")
        self.assertEqual(presets.choose("go", str(write(SYNTHETIC))).name, "synthetic")


class MergeOrderTest(unittest.TestCase):
    def test_defaults_then_preset_then_answers(self):
        preset = presets.load(str(write(SYNTHETIC))).config
        answers = {"policy": {"max_workers": 5}, "commands": {"test": "answer-test"}}
        data = presets.compose(
            {"commands": {"format": "", "lint": "", "test": ""}}, preset, answers
        )
        resolved = config.merge(config.DEFAULTS, data)
        self.assertEqual(resolved["commands"]["test"], "answer-test")  # answers > preset
        self.assertEqual(resolved["commands"]["lint"], "widgetlint .")  # preset > baseline
        self.assertEqual(resolved["policy"]["max_workers"], 5)  # answers > preset
        self.assertEqual(resolved["policy"]["max_codex"], 1)  # defaults survive
        self.assertEqual(resolved["board"]["roadmap_categories"]["UI"], "widgets")
        self.assertEqual(resolved["board"]["roadmap_categories"]["HU"], "human check")

    def test_compose_does_not_mutate_its_inputs(self):
        preset = {"commands": {"test": "a"}}
        answers = {"commands": {"test": "b"}}
        presets.compose({}, preset, answers)
        self.assertEqual(preset, {"commands": {"test": "a"}})


class TomlWriteTest(unittest.TestCase):
    def test_round_trips_scalars_lists_and_nested_tables(self):
        data = {
            "a": {"s": 'q"uote\\', "b": True, "n": 3, "l": ["x", "y"], "sub": {"k": "v"}},
            "hot": {"files": {"src/main.py": 10}},
            "empty": {},
        }
        text = tomlwrite.dumps(data, header="# hi\n")
        self.assertTrue(text.startswith("# hi\n"))
        parsed = tomllib.loads(text)
        self.assertEqual(parsed["a"], data["a"])
        self.assertEqual(parsed["hot"], data["hot"])
        self.assertNotIn("empty", parsed)

    def test_round_trips_characters_beyond_the_basic_plane(self):
        # TOML rejects the surrogate pair JSON writes for them.
        text = "\U0001f4dd \\ud83d \u00e9 \x7f \n"
        data = {"a": {"s": text, "l": [text, 1, True], text: "key"}}
        self.assertEqual(tomllib.loads(tomlwrite.dumps(data)), data)


class InitIntegrationTest(InstallTestCase):
    def toml(self, target):
        return tomllib.loads((target / "ravdo.toml").read_text())

    def test_default_install_uses_the_generic_preset(self):
        target = self.box.base / "plain"
        self.install_ok(target)
        data = self.toml(target)
        self.assertEqual(data["commands"], {"format": "", "lint": "", "test": ""})
        self.assertTrue((target / ".ravdo" / "presets" / "generic.toml").is_file())
        self.assertIn("# Preset: generic", (target / "ravdo.toml").read_text())

    def test_unmatched_stack_notes_the_fallback_to_generic(self):
        # Every bundled stack has a preset, so run a copy of ravdo that lacks the rails one.
        source = self.box.base / "source"
        for name in ("framework", "scaffold"):
            shutil.copytree(support.REPO / name, source / name)
        (source / "framework" / "presets" / "rails.toml").unlink()
        target = self.box.base / "unmatched"
        cli = str(source / "framework" / "ravdo")
        command = [cli, "init", str(target), *COMMITTED, "--stack", "rails"]
        done = self.box.run(command, self.box.base)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertIn("no preset for stack rails", done.stderr)
        self.assertEqual(self.toml(target)["project"]["stack"], "rails")

    def test_chosen_preset_is_merged_under_the_answers(self):
        target = self.box.base / "widgets"
        path = write(SYNTHETIC)
        self.install_ok(target, "--preset", str(path), "--kind", "cli", "--name", "Widgets")
        data = self.toml(target)
        self.assertEqual(data["commands"]["test"], "widgettest")
        self.assertEqual(data["commands"]["run"], "widget run")
        self.assertEqual(data["check"]["jobs"], ["lint", "test", "smoke"])
        self.assertEqual(data["check"]["extra"], {"smoke": "widget smoke"})
        self.assertEqual(data["board"]["lanes"], ["ui", "core"])
        self.assertEqual(data["hotspots"]["files"], {"src/main.widget": 400})
        self.assertEqual(data["project"]["kind"], "cli")  # an answer
        self.assertEqual(data["project"]["name"], "Widgets")
        self.assertEqual(data["board"]["backend"], "backlog-md")
        self.assertNotIn("preset", data)
        cfg = config.load(target)
        self.assertEqual(cfg.get("policy", "max_workers"), 2)
        self.assertEqual(cfg.get("board", "roadmap_categories")["UI"], "widgets")

    def test_project_rules_land_in_a_new_agents_file_only(self):
        fresh = self.box.base / "fresh"
        self.install_ok(fresh, "--preset", str(write(SYNTHETIC)))
        agents = (fresh / "AGENTS.md").read_text()
        self.assertIn("Keep the widgets tidy.", agents)
        self.assertIn("A widget change needs a screenshot.", agents)
        self.assertLess(agents.index("ravdo:end"), agents.index("Keep the widgets tidy."))
        mine = self.box.existing_repo()
        self.install_ok(mine, "--preset", str(write(SYNTHETIC)))
        self.assertNotIn(
            "Keep the widgets tidy.", (mine / "AGENTS.md").read_text().split("ravdo:end")[-1]
        )

    def test_a_bad_or_unknown_preset_is_refused_before_any_write(self):
        bad = write('[commands]\ntest = ""\n', "bad.toml")
        for value in ("cobol", str(bad), "/nonexistent/x.toml"):
            with self.subTest(value=value):
                target = self.box.base / "refused"
                done = self.box.install(target, "--preset", value)
                self.assertEqual(done.returncode, 1, done.stdout)
                self.assertIn("preset", done.stderr)
                self.assertFalse(target.exists())


if __name__ == "__main__":
    unittest.main()
