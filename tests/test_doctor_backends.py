"""Doctor reports effective seams without claiming missing adapters exist."""

import contextlib
import io
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import support  # noqa: F401
from ravdo import config, doctor


class DoctorBackendsTest(unittest.TestCase):
    def report(self, extra=None):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / ".ravdo").mkdir()
            data = config.merge(config.DEFAULTS, {"project": {"name": "synthetic"}})
            cfg = config.Config(root, config.merge(data, extra or {}))
            output = io.StringIO()
            with (
                contextlib.redirect_stdout(output),
                patch.object(doctor.shutil, "which", return_value="tool"),
                patch.object(doctor.presets, "names", return_value=["generic"]),
            ):
                rc = doctor.main(cfg)
            return rc, output.getvalue()

    def test_defaults_distinguish_fixed_unconfigured_and_absent_seams(self):
        rc, out = self.report()
        for line in (
            "records store markdown-files (bundled)",
            "telemetry store jsonl (bundled)",
            "check runner: bundled",
            "test command: unconfigured",
            "full test command: unconfigured (falls back to test)",
            "format command: unconfigured",
            "smoke command: unconfigured",
            "worker launcher: herdr (bundled)",
            "worker monitor: herdr (bundled)",
            "notifier: stdout (bundled)",
            "presets: none recorded (bundled: generic)",
            "release/publish: local (bundled, plan-only)",
        ):
            self.assertIn(line, out)
        self.assertEqual(rc, 0, out)

    def test_command_overrides_do_not_claim_to_replace_internal_stores(self):
        rc, out = self.report(
            {
                "commands": {
                    "test": "synthetic-test",
                    "test_full": "synthetic-full",
                    "format": "synthetic-format",
                    "override": {
                        "records": "tools/records",
                        "telemetry": "tools/telemetry",
                        "worker": "tools/worker",
                        "check": "tools/check",
                        "test": "tools/test",
                        "release": "tools/release",
                    },
                }
            }
        )
        self.assertIn("records store markdown-files (bundled)", out)
        self.assertIn("telemetry store jsonl (bundled)", out)
        for seam, command in (
            ("check runner", "check"),
            ("test command", "test"),
            ("full test command", "test"),
            ("worker launcher", "worker"),
            ("worker monitor", "worker"),
            ("release/publish", "release"),
        ):
            self.assertIn(f"{seam}: command override -> tools/{command}", out)
        self.assertIn("format command: project shell ([commands].format)", out)
        self.assertIn("notifier: unknown (worker command override)", out)
        self.assertEqual(rc, 1, "the existing override check must still flag missing tools")

    def test_full_command_fallback_and_separate_command(self):
        _, out = self.report({"commands": {"test": "synthetic-test"}})
        self.assertIn("test command: project shell ([commands].test)", out)
        self.assertIn(
            "full test command: project shell ([commands].test) (falls back to test)", out
        )
        _, out = self.report({"commands": {"test_full": "synthetic-full"}})
        self.assertIn("full test command: project shell ([commands].test_full)", out)

    def test_smoke_reports_whether_it_is_configured(self):
        _, out = self.report({"commands": {"smoke": "synthetic-smoke"}})
        self.assertIn("smoke command: project shell ([commands].smoke)", out)


if __name__ == "__main__":
    unittest.main()
