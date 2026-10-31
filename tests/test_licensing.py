"""The licensing check: off by default, and each rule failing on its own fixture registry."""

import contextlib
import hashlib
import io
import tempfile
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
    root = Path(tempfile.mkdtemp())
    for rel, data in (files if files is not None else {"third_party/lib.txt": BODY}).items():
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        (root / rel).write_bytes(data)
    if registry is not None:
        (root / "licenses").mkdir()
        (root / "licenses/registry.toml").write_text(registry)
    if credits is not None:
        (root / "CREDITS.md").write_text("# Credits\n\n" + credits)
    return root


def run(root: Path, **over) -> tuple[int, str]:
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
        rc = licensing.main(root, lic)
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


class WiringTest(unittest.TestCase):
    def test_defaults_leave_the_check_off(self):
        self.assertIs(config.DEFAULTS["licensing"]["check"], False)

    def _steps(self, toml: str) -> list[str]:
        root = Path(tempfile.mkdtemp())
        (root / "ravdo.toml").write_text(toml)
        return [name for name, _ in check.quick_steps(config.load(root))]

    def test_the_step_is_absent_unless_enabled(self):
        self.assertNotIn("licensing", self._steps(""))

    def test_the_step_runs_when_enabled(self):
        self.assertIn("licensing", self._steps("[licensing]\ncheck = true\n"))


if __name__ == "__main__":
    unittest.main()
