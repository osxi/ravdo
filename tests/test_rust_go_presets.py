"""PRE-006: install the bundled Rust and Go presets into minimal stack fixtures."""

import shutil
import tomllib

import support
from test_install import InstallTestCase


class RustGoPresetsTest(InstallTestCase):
    def assert_fixture_install(self, stack, commands):
        target = self.box.base / stack
        shutil.copytree(support.REPO / "tests" / "fixtures" / "presets" / stack, target)
        done = self.install_ok(target, "--yes", "--allow-dirty")
        data = tomllib.loads((target / "ravdo.toml").read_text())
        self.assertEqual(data["project"]["stack"], stack)
        self.assertEqual(data["commands"], commands)
        self.assertIn(f"# Preset: {stack}", (target / "ravdo.toml").read_text())
        self.assertTrue((target / ".ravdo" / "presets" / f"{stack}.toml").is_file())
        self.assertNotIn("no preset for stack", done.stderr)
        doctor = self.box.ravdo(target, "doctor")
        listing = next(line for line in doctor.stdout.splitlines() if "presets:" in line)
        self.assertIn(f"presets: {stack} selected at init (bundled: ", listing)
        self.assertIn(stack, listing.split("(bundled: ")[1].rstrip(")").split(", "))

    def test_rust_fixture_installs_with_cargo_commands(self):
        self.assert_fixture_install(
            "rust",
            {
                "setup": "sh .ravdo/presets/rust/rust-tool setup",
                "format": "cargo fmt --all",
                "format_check": "cargo fmt --all --check",
                "lint": "sh .ravdo/presets/rust/rust-tool lint --all-targets -- -D warnings",
                "test": "sh .ravdo/presets/rust/rust-tool test",
            },
        )

    def test_go_fixture_installs_with_go_commands(self):
        self.assert_fixture_install(
            "go",
            {
                "setup": "go mod download",
                "format": "gofmt -w .",
                "format_check": "sh .ravdo/presets/go/go-tool format-check",
                "lint": "go vet ./...",
                "test": "go test ./...",
            },
        )
