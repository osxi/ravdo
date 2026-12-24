"""The licensing check: off by default, and each rule failing on its own fixture registry."""

import contextlib
import hashlib
import io
import json
import shlex
import sys
import unittest
from pathlib import Path

import support  # noqa: F401
from ravdo import check, config, licensing

ALLOW = ["MIT", "Apache-2.0"]
BODY = b"synthetic third-party file\n"
DIGEST = hashlib.sha256(BODY).hexdigest()


def entry(**over) -> str:
    fields = {
        "path": "third_party/lib.txt",
        "source": "https://example.com/lib",
        "author": "Example Author",
        "license": "MIT",
        "date": "2026-01-02",
        "modification": "none",
        "hash": DIGEST,
    }
    fields.update(over)
    return "[[file]]\n" + "".join(f'{k} = "{v}"\n' for k, v in fields.items() if v is not None)


def project(
    registry: str | None,
    credits: str | None = "- third_party/lib.txt: Example Author, MIT\n",
    files: dict[str, bytes] | None = None,
) -> Path:
    root = support.mkdtemp()
    for rel, data in (files if files is not None else {"third_party/lib.txt": BODY}).items():
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        (root / rel).write_bytes(data)
    if registry is not None:
        (root / "licenses").mkdir()
        (root / "licenses/registry.toml").write_text(registry)
    if credits is not None:
        (root / "CREDITS.md").write_text("# Credits\n\n" + credits)
    return root


def run(root: Path, command: str = "", timeout: int = 60, **over) -> tuple[int, str]:
    lic = {
        "mode": "open",
        "allowlist": ALLOW,
        "check": True,
        "registry": "licenses/registry.toml",
        "credits": "CREDITS.md",
        "third_party": ["third_party/"],
        **over,
    }
    with contextlib.redirect_stdout(io.StringIO()) as out:
        rc = licensing.main(root, lic, command, timeout)
    return rc, out.getvalue()


class LicensingTest(unittest.TestCase):
    def test_a_registered_credited_allowed_file_passes(self):
        self.assertEqual(run(project(entry()))[0], 0)

    def test_an_unlisted_license_fails(self):
        rc, out = run(project(entry(license="GPL-3.0-only")))
        self.assertEqual(rc, 1)
        self.assertIn("GPL-3.0-only", out)

    def test_a_missing_hash_fails(self):
        rc, out = run(project(entry(hash=None)))
        self.assertEqual(rc, 1)
        self.assertIn("hash", out)

    def test_a_wrong_hash_fails(self):
        rc, out = run(project(entry(hash="0" * 64)))
        self.assertEqual(rc, 1)
        self.assertIn("does not match", out)

    def test_a_missing_field_fails(self):
        rc, out = run(project(entry(source=None)))
        self.assertEqual(rc, 1)
        self.assertIn("source", out)

    def test_a_file_missing_from_credits_fails(self):
        rc, out = run(project(entry(), credits="nothing here\n"))
        self.assertEqual(rc, 1)
        self.assertIn("not credited", out)

    def test_a_missing_credits_file_fails(self):
        self.assertEqual(run(project(entry(), credits=None))[0], 1)

    def test_an_unregistered_third_party_file_fails(self):
        files = {"third_party/lib.txt": BODY, "third_party/sneaky.bin": b"x"}
        rc, out = run(project(entry(), files=files))
        self.assertEqual(rc, 1)
        self.assertIn("third_party/sneaky.bin", out)
        self.assertIn("not registered", out)

    def test_a_registered_file_that_is_gone_fails(self):
        rc, out = run(project(entry(), files={}))
        self.assertEqual(rc, 1)
        self.assertIn("missing", out)

    def test_an_unregistered_file_fails_without_any_registry(self):
        rc, out = run(project(None))
        self.assertEqual(rc, 1)
        self.assertIn("not registered", out)

    def test_no_registry_and_no_third_party_files_passes(self):
        self.assertEqual(run(project(None, credits=None, files={}))[0], 0)

    def test_a_bad_mode_fails(self):
        self.assertEqual(run(project(entry()), mode="shared")[0], 1)

    def test_license_match_ignores_case(self):
        self.assertEqual(run(project(entry(license="mit")))[0], 0)


def printing(text: str, rc: int = 0) -> str:
    """A command that prints `text` on stdout and exits `rc`."""
    code = f"import sys; sys.stdout.write({text!r}); sys.exit({rc})"
    return shlex.join([sys.executable, "-c", code])


def reporting(*licenses) -> str:
    deps = [{"name": f"dep{i}", "version": "1.0.0", "license": x} for i, x in enumerate(licenses)]
    return printing(json.dumps({"dependencies": deps}))


class DependencyFindingsTest(unittest.TestCase):
    """[commands].licenses: a preset's command reports dependencies, the check judges them."""

    def judge(self, command: str, **over) -> tuple[int, str]:
        return run(project(None, files={}), command, **over)

    def test_allowed_licenses_pass_whatever_their_case(self):
        self.assertEqual(self.judge(reporting("MIT", "apache-2.0")), (0, ""))

    def test_no_dependencies_pass(self):
        self.assertEqual(self.judge(reporting()), (0, ""))

    def test_not_judged_is_printed_on_every_check_and_other_unknowns_still_fail(self):
        dep = {
            "name": "other-system",
            "version": "1",
            "license": None,
            "not_judged": "optional dependency for another system",
        }
        for _ in range(2):
            rc, out = self.judge(printing(json.dumps({"dependencies": [dep]})))
            self.assertEqual(rc, 0)
            self.assertIn("other-system@1: not judged: optional dependency for another system", out)
        unknown = {"name": "required", "version": "1", "license": None}
        rc, out = self.judge(printing(json.dumps({"dependencies": [dep, unknown]})))
        self.assertEqual(rc, 1)
        self.assertIn("required@1: license unknown", out)

    def test_invalid_not_judged_reports_fail(self):
        for reason, license in (
            ("", None),
            (True, None),
            ("arbitrary", None),
            ("optional dependency for another system", "GPL-3.0"),
        ):
            dep = {"name": "a", "version": "1", "license": license, "not_judged": reason}
            self.assertEqual(self.judge(printing(json.dumps({"dependencies": [dep]})))[0], 1)

    def test_an_unlisted_license_fails_and_names_the_dependency(self):
        rc, out = self.judge(reporting("MIT", "GPL-3.0-only"))
        self.assertEqual(rc, 1)
        self.assertIn("dependency dep1@1.0.0: license GPL-3.0-only is not on the allowlist", out)
        self.assertNotIn("dep0", out)

    def test_an_unknown_license_is_reported_as_unknown(self):
        for value in (None, "", "  "):
            with self.subTest(value):
                rc, out = self.judge(reporting(value))
                self.assertEqual(rc, 1)
                self.assertIn("dependency dep0@1.0.0: license unknown", out)

    def test_an_expression_is_matched_as_written(self):
        command = reporting("(MIT OR Apache-2.0)")
        self.assertEqual(self.judge(command)[0], 1)
        self.assertEqual(self.judge(command, allowlist=["(MIT OR Apache-2.0)"])[0], 0)

    def test_a_failing_command_fails_even_when_it_printed_a_clean_list(self):
        rc, out = self.judge(printing('{"dependencies": []}', rc=3))
        self.assertEqual(rc, 1)
        self.assertIn("[commands].licenses failed (exit 3)", out)

    def test_a_failing_command_shows_what_it_said(self):
        rc, out = self.judge("echo widget-is-broken >&2; exit 2")
        self.assertEqual(rc, 1)
        self.assertIn("widget-is-broken", out)

    def test_output_it_cannot_read_fails(self):
        cases = (
            "",
            "all good",
            "[]",
            "{}",
            '{"dependencies": {}}',
            '{"dependencies": ["left-pad"]}',
            '{"dependencies": [{"version": "1", "license": "MIT"}]}',
            '{"dependencies": [{"name": "", "version": "1", "license": "MIT"}]}',
            '{"dependencies": [{"name": "a", "license": "MIT"}]}',
            '{"dependencies": [{"name": "a", "version": "1"}]}',
            '{"dependencies": [{"name": "a", "version": "1", "license": ["MIT"]}]}',
        )
        for text in cases:
            with self.subTest(text):
                rc, out = self.judge(printing(text))
                self.assertEqual(rc, 1)
                self.assertIn("[commands].licenses printed unreadable output", out)

    def test_bytes_that_are_not_utf8_are_unreadable(self):
        rc, out = self.judge("printf 'caf\\351'")
        self.assertEqual(rc, 1)
        self.assertIn("unreadable output", out)

    def test_a_command_that_hangs_fails(self):
        rc, out = self.judge("sleep 30", timeout=1)
        self.assertEqual(rc, 1)
        self.assertIn("timed out after 1s", out)

    def test_registry_problems_are_still_reported(self):
        rc, out = run(project(entry(license="GPL-2.0")), reporting("AGPL-3.0"))
        self.assertEqual(rc, 1)
        self.assertIn("GPL-2.0", out)
        self.assertIn("AGPL-3.0", out)


class WiringTest(unittest.TestCase):
    def test_defaults_leave_the_check_off(self):
        self.assertIs(config.DEFAULTS["licensing"]["check"], False)

    def _steps(self, toml: str) -> list[str]:
        root = support.mkdtemp()
        (root / "ravdo.toml").write_text(toml)
        return [name for name, _ in check.quick_steps(config.load(root))]

    def test_the_step_is_absent_unless_enabled(self):
        self.assertNotIn("licensing", self._steps(""))

    def test_the_step_runs_when_enabled(self):
        self.assertIn("licensing", self._steps("[licensing]\ncheck = true\n"))

    def _licensing_step(self, check_on: str) -> tuple[Path, int]:
        root = support.mkdtemp()
        (root / "ravdo.toml").write_text(
            f'[licensing]\ncheck = {check_on}\n[commands]\nlicenses = "touch ran; exit 1"\n'
        )
        steps = dict(check.quick_steps(config.load(root)))
        with contextlib.redirect_stdout(io.StringIO()):
            return root, steps["licensing"]() if "licensing" in steps else 0

    def test_the_command_runs_only_when_the_check_is_on(self):
        root, rc = self._licensing_step("false")
        self.assertEqual((rc, (root / "ran").exists()), (0, False))
        root, rc = self._licensing_step("true")
        self.assertEqual((rc, (root / "ran").exists()), (1, True))


if __name__ == "__main__":
    unittest.main()
