import unittest
from pathlib import Path
from unittest.mock import patch

import support  # noqa: F401
from ravdo import config, config_shape, doctor_checks

OPTIONAL = {
    "project.changelog",
    "check.changelog_guard",
    "commands.setup",
    "commands.licenses",
    "worker.launcher",
    "worker.monitor",
    "worker.notifier",
    "worker.sandbox",
    "worker.sandbox_write",
    "release.adapter",
    "telemetry.store",
    "telemetry.branch_regex",
    "telemetry.merge_subject",
    "telemetry.done_subject",
    "telemetry.fix_subject",
}


class ConfigTest(unittest.TestCase):
    def test_optional_keys_are_declared_but_stay_unset_in_resolved_config(self):
        self.assertTrue(OPTIONAL <= set(config_shape.shape(config.DEFAULTS)))
        root = self.project("")
        for cfg in (
            config.load(root),
            config.Config(root, config.DEFAULTS),
            config.of(support.mkdtemp()),
        ):
            for path in OPTIONAL:
                with self.subTest(path=path):
                    self.assertEqual(cfg.get(*path.split("."), default="unset"), "unset")
                    self.assertNotIn(path, config_shape.shape(cfg.data))
            self.assertEqual(cfg.get("worker", default={}), {})
            self.assertNotIn("worker", cfg.data)
            self.assertNotIn("release", cfg.data)
            self.assertNotIn("merge_subject", cfg.get("telemetry"))

    def test_optional_values_survive_loading_and_having_including_false_and_empty(self):
        cfg = config.load(
            self.project(
                '[worker]\nlauncher = "custom"\nsandbox_write = []\n'
                '[check]\nchangelog_guard = false\n[telemetry]\nmerge_subject = ""\n'
            )
        )
        self.assertEqual(cfg.get("worker", "launcher"), "custom")
        self.assertEqual(cfg.get("worker", "sandbox_write"), [])
        self.assertIs(cfg.get("check", "changelog_guard"), False)
        self.assertEqual(cfg.get("telemetry", "merge_subject"), "")
        self.assertEqual(
            cfg.having({"worker": {"monitor": "custom"}}).get("worker", "monitor"), "custom"
        )

    def test_doctor_recognizes_defaults_without_a_separate_optional_allowlist(self):
        self.assertFalse(hasattr(doctor_checks, "OPTIONAL_KEYS"))
        for path in OPTIONAL:
            raw = {}
            node = raw
            parts = path.split(".")
            for part in parts[:-1]:
                node = node.setdefault(part, {})
            node[parts[-1]] = "synthetic"
            self.assertEqual(doctor_checks.unknown_keys(raw), [], path)

    def project(self, toml: str) -> Path:
        root = support.mkdtemp()
        (root / "ravdo.toml").write_text(toml)
        return root

    def test_defaults_fill_in_and_tables_merge(self):
        cfg = config.load(
            self.project('[project]\nname = "x"\nprefix = "ab"\n[policy]\nmax_workers = 2\n')
        )
        self.assertEqual(cfg.prefix, "AB")
        self.assertEqual(cfg.get("policy", "max_workers"), 2)
        self.assertEqual(cfg.get("policy", "max_codex"), 1)  # default kept
        self.assertEqual(cfg.get("policy", "codex_retry_cap"), 6)
        self.assertEqual(cfg.get("nope", "x", default=7), 7)
        self.assertFalse(cfg.is_self)

    def test_defaults_are_not_mutated_by_loading(self):
        before = config.DEFAULTS["policy"]["max_workers"]
        config.load(self.project("[policy]\nmax_workers = 9\n"))
        self.assertEqual(config.DEFAULTS["policy"]["max_workers"], before)

    def test_find_root_walks_up_and_honors_the_env_override(self):
        root = self.project("")
        deep = root / "a" / "b"
        deep.mkdir(parents=True)
        with patch.dict("os.environ", {}, clear=False):
            with patch.dict("os.environ", {"RAVDO_ROOT": ""}):
                self.assertEqual(config.find_root(deep), root.resolve())
            self.assertIsNone(config.find_root(support.mkdtemp()))
        with patch.dict("os.environ", {"RAVDO_ROOT": str(root)}):
            self.assertEqual(config.find_root(Path("/")), root.resolve())

    def test_plugin_defaults(self):
        cfg = config.load(self.project(""))
        self.assertEqual(cfg.get("ravdo", "protocol"), 1)
        self.assertEqual(cfg.get("plugins", "dir"), ".ravdo-plugins")
        self.assertEqual(cfg.get("commands", "override"), {})

    def test_to_json_is_sorted_and_turns_dates_into_text(self):
        cfg = config.load(self.project("[b]\nwhen = 2026-01-02\n[a]\nx = 1\n"))
        text = config.to_json(cfg)
        self.assertLess(text.index('"a"'), text.index('"b"'))
        self.assertIn('"when": "2026-01-02"', text)
        self.assertTrue(text.endswith("\n"))

    def test_missing_config_is_an_error(self):
        with self.assertRaises(FileNotFoundError):
            config.load(support.mkdtemp())


if __name__ == "__main__":
    unittest.main()
