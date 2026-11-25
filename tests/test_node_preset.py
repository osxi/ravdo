"""PRE-005: the Node preset installs into a package.json fixture; its helper detects tools."""

import json
import os
import shutil
import subprocess
import tomllib

import support
from test_install import InstallTestCase

HELPER = support.REPO / "framework" / "presets" / "node" / "node-tool"
SCRIPTS = json.dumps(
    {"scripts": {"test": "vitest run", "lint": "eslint .", "format": "prettier ."}}
)


class NodePresetTest(InstallTestCase):
    def install_fixture(self):
        target = self.box.base / "node"
        shutil.copytree(support.REPO / "tests" / "fixtures" / "presets" / "node", target)
        done = self.install_ok(target, "--preset", "node", "--yes", "--allow-dirty")
        return target, done

    def test_fixture_installs_with_helper_commands(self):
        target, done = self.install_fixture()
        text = (target / "ravdo.toml").read_text()
        data = tomllib.loads(text)
        self.assertIn("# Preset: node", text)
        tool = "sh .ravdo/presets/node/node-tool"
        for name in ("format", "lint", "test"):
            self.assertEqual(data["commands"][name], f"{tool} {name}", name)
        self.assertTrue((target / ".ravdo" / "presets" / "node" / "node-tool").is_file())
        self.assertNotIn("no preset for stack", done.stderr)

    def test_installed_helper_runs_the_package_scripts(self):
        target, _ = self.install_fixture()
        # A stand-in npm: this machine's real one may be a version-manager shim with no version set.
        stub = self.box.base / "stub-bin"
        stub.mkdir()
        (stub / "npm").write_text('#!/bin/sh\necho "stub-npm $*"\n')
        (stub / "npm").chmod(0o755)
        env = {**os.environ, "PATH": f"{stub}:{os.environ['PATH']}"}
        for name in ("test", "lint", "format"):
            out = subprocess.run(
                ["sh", ".ravdo/presets/node/node-tool", name],
                cwd=target,
                env=env,
                capture_output=True,
                text=True,
            )
            self.assertEqual(out.returncode, 0, out.stderr)
            self.assertEqual(out.stdout.strip(), f"stub-npm run {name}")
        # With no format script and no prettier config the helper skips, with a message.
        (target / "package.json").write_text('{"scripts": {"test": "x"}}')
        out = subprocess.run(
            ["sh", ".ravdo/presets/node/node-tool", "format"],
            cwd=target,
            env=env,
            capture_output=True,
            text=True,
        )
        self.assertEqual(out.returncode, 0)
        self.assertIn("format skipped", out.stderr)

        (target / "package.json").write_text('{"eslintConfig": {}}')
        out = subprocess.run(
            ["sh", ".ravdo/presets/node/node-tool", "lint"],
            cwd=target,
            env=env,
            capture_output=True,
            text=True,
        )
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertEqual(out.stdout.strip(), "stub-npm exec -- eslint .")


class NodeToolTest(InstallTestCase):
    def run_helper(self, files, word, *args):
        root = self.box.base / f"proj-{word}-{len(list(self.box.base.iterdir()))}"
        root.mkdir()
        for name, body in files.items():
            (root / name).write_text(body)
        env = {"PATH": "/usr/bin:/bin", "NODE_TOOL_DRY": "1"}
        return subprocess.run(
            ["sh", str(HELPER), word, *args], cwd=root, env=env, capture_output=True, text=True
        )

    def dry(self, files, word, *args):
        out = self.run_helper(files, word, *args)
        self.assertEqual(out.returncode, 0, out.stderr)
        return out.stdout.strip()

    def test_script_is_preferred(self):
        files = {"package.json": SCRIPTS}
        self.assertEqual(self.dry(files, "test"), "npm run test")
        self.assertEqual(self.dry(files, "lint"), "npm run lint")
        self.assertEqual(self.dry(files, "format"), "npm run format")

    def test_package_manager_comes_from_the_lockfile(self):
        cases = {
            "pnpm-lock.yaml": "pnpm run test",
            "yarn.lock": "yarn run test",
            "bun.lockb": "bun run test",
            "bun.lock": "bun run test",
            "package-lock.json": "npm run test",
        }
        for lock, expected in cases.items():
            files = {"package.json": SCRIPTS, lock: ""}
            self.assertEqual(self.dry(files, "test"), expected, lock)

    def test_extra_arguments_reach_the_script(self):
        files = {"package.json": SCRIPTS}
        self.assertEqual(self.dry(files, "test", "--watch"), "npm run test -- --watch")
        files = {"package.json": SCRIPTS, "pnpm-lock.yaml": ""}
        self.assertEqual(self.dry(files, "test", "--watch"), "pnpm run test --watch")

    def test_tool_config_stands_in_for_a_missing_script(self):
        files = {"package.json": "{}", "eslint.config.js": "", "vitest.config.ts": ""}
        self.assertEqual(self.dry(files, "lint"), "npm exec -- eslint .")
        self.assertEqual(self.dry(files, "test"), "npm exec -- vitest run")
        files = {"package.json": "{}", "jest.config.js": "", "yarn.lock": ""}
        self.assertEqual(self.dry(files, "test"), "yarn jest")
        files = {"package.json": "{}", ".prettierrc": "", "pnpm-lock.yaml": ""}
        self.assertEqual(self.dry(files, "format"), "pnpm exec prettier --write .")

    def test_unconfigured_tools_are_skipped_with_a_message(self):
        for word in ("test", "lint", "format"):
            out = self.run_helper({"package.json": "{}"}, word)
            self.assertEqual(out.returncode, 0, out.stderr)
            self.assertEqual(out.stdout, "")
            self.assertIn(f"node-tool: no {word} configured; {word} skipped", out.stderr)

    def test_inline_configs_stand_in_for_missing_scripts(self):
        cases = (
            ("eslintConfig", "lint", {}, "npm exec -- eslint ."),
            ("prettier", "format", {}, "npm exec -- prettier --write ."),
            ("jest", "test", {"test": "fixture"}, "npm exec -- jest"),
        )
        for key, word, config, expected in cases:
            with self.subTest(key=key):
                files = {"package.json": json.dumps({key: config})}
                self.assertEqual(self.dry(files, word, "--extra"), expected + " --extra")
                files["package.json"] = json.dumps({key: config, "scripts": {word: "x"}})
                self.assertEqual(self.dry(files, word), f"npm run {word}")

    def test_config_names_inside_other_values_do_not_configure_tools(self):
        data = {
            "description": '"eslintConfig": {}, "prettier": {}, "jest": {}',
            "metadata": {"eslintConfig": {}, "prettier": {}, "jest": {}},
        }
        for word in ("lint", "format", "test"):
            out = self.run_helper({"package.json": json.dumps(data)}, word)
            self.assertEqual(out.returncode, 0, out.stderr)
            self.assertEqual(out.stdout, "")
            self.assertIn(f"{word} skipped", out.stderr)

    def test_missing_package_json_fails(self):
        out = self.run_helper({}, "test")
        self.assertEqual(out.returncode, 2)
        self.assertIn("package.json", out.stderr)
