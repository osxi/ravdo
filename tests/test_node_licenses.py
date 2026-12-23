"""PRE-007: the Node preset reports each locked dependency's declared license."""

import json
import subprocess
import tomllib
import unittest

import support
from test_install import InstallTestCase

HELPER = support.REPO / "framework" / "presets" / "node" / "node-tool"


def lock(packages: dict) -> str:
    return json.dumps({"lockfileVersion": 3, "packages": {"": {"name": "app"}, **packages}})


def manifest(**deps) -> str:
    return json.dumps({"name": "app", "dependencies": deps})


class NodeLicensesTest(InstallTestCase):
    def helper(self, files: dict[str, str]):
        root = self.box.base / f"proj-{len(list(self.box.base.iterdir()))}"
        for name, body in files.items():
            (root / name).parent.mkdir(parents=True, exist_ok=True)
            (root / name).write_text(body)
        return subprocess.run(
            ["sh", str(HELPER), "licenses"], cwd=root, capture_output=True, text=True
        )

    def found(self, files: dict[str, str]) -> list[tuple]:
        out = self.helper(files)
        self.assertEqual(out.returncode, 0, out.stderr)
        deps = json.loads(out.stdout)["dependencies"]
        return [(d["name"], d["version"], d["license"]) for d in deps]

    def refused(self, files: dict[str, str]) -> str:
        out = self.helper(files)
        self.assertNotEqual(out.returncode, 0, out.stdout)
        self.assertEqual(out.stdout, "")
        self.assertIn("node-tool licenses:", out.stderr)
        return out.stderr

    def test_the_lockfile_lists_every_package_and_its_license(self):
        packages = {
            "node_modules/a": {"version": "1.0.0", "license": "MIT"},
            "node_modules/@scope/b": {"version": "2.0.0", "license": "ISC", "dev": True},
            "node_modules/a/node_modules/c": {"version": "3.0.0", "license": "GPL-3.0"},
            "node_modules/alias": {"name": "real", "version": "4.0.0", "license": "MIT"},
        }
        files = {
            "package.json": manifest(a="^1", alias="npm:real@4"),
            "package-lock.json": lock(packages),
        }
        self.assertEqual(
            self.found(files),
            [
                ("@scope/b", "2.0.0", "ISC"),
                ("a", "1.0.0", "MIT"),
                ("c", "3.0.0", "GPL-3.0"),
                ("real", "4.0.0", "MIT"),
            ],
        )

    def test_the_installed_package_fills_in_only_for_the_locked_version(self):
        entries = {
            f"node_modules/{n}": {"version": "1.0.0"} for n in ("here", "old", "gone", "legacy")
        }
        files = {"package.json": "{}", "package-lock.json": lock(entries)}
        files["node_modules/here/package.json"] = '{"version": "1.0.0", "license": "MIT"}'
        files["node_modules/old/package.json"] = '{"version": "0.9.0", "license": "MIT"}'
        files["node_modules/legacy/package.json"] = (
            '{"version": "1.0.0", "licenses": [{"type": "MIT"}]}'
        )
        files["node_modules/legacy/LICENSE"] = "MIT License\n"  # text is never read as a license
        self.assertEqual(
            {name: found for name, _, found in self.found(files)},
            {"here": "MIT", "old": None, "gone": None, "legacy": None},
        )

    def test_workspace_folders_and_links_are_not_dependencies(self):
        packages = {
            "packages/own": {"name": "own", "version": "1.0.0"},
            "node_modules/own": {"resolved": "packages/own", "link": True},
            "packages/own/node_modules/d": {"version": "1.0.0", "license": "MIT"},
        }
        files = {"package.json": manifest(own="*"), "package-lock.json": lock(packages)}
        self.assertEqual(self.found(files), [("d", "1.0.0", "MIT")])

    def test_the_shrinkwrap_wins_over_the_package_lock(self):
        files = {
            "package.json": "{}",
            "npm-shrinkwrap.json": lock({"node_modules/s": {"version": "1", "license": "MIT"}}),
            "package-lock.json": lock({}),
        }
        self.assertEqual(self.found(files), [("s", "1", "MIT")])

    def test_no_dependencies_and_no_lockfile_is_an_empty_list(self):
        self.assertEqual(self.found({"package.json": "{}"}), [])
        self.assertEqual(self.found({"package.json": '{"devDependencies": {}}'}), [])

    def test_declared_dependencies_without_a_lockfile_are_refused(self):
        for key in ("dependencies", "devDependencies", "optionalDependencies", "peerDependencies"):
            with self.subTest(key):
                files = {"package.json": json.dumps({key: {"a": "1"}})}
                self.assertIn("lockfile", self.refused(files))
        self.assertIn("lockfile", self.refused({"package.json": '{"workspaces": ["p/*"]}'}))

    def test_a_lockfile_that_misses_a_declared_dependency_is_refused(self):
        files = {"package.json": manifest(added="1"), "package-lock.json": lock({})}
        self.assertIn("added", self.refused(files))

    def test_other_package_managers_are_not_covered(self):
        for name in ("pnpm-lock.yaml", "yarn.lock", "bun.lock", "bun.lockb"):
            with self.subTest(name):
                self.assertIn("not covered", self.refused({"package.json": "{}", name: ""}))

    def test_what_it_cannot_read_is_refused(self):
        v1 = json.dumps({"lockfileVersion": 1, "dependencies": {}})
        for body in (v1, "{not json", "[]", '{"packages": []}', lock({"node_modules/a": 3})):
            with self.subTest(body):
                self.refused({"package.json": "{}", "package-lock.json": body})
        self.refused({"package.json": "{not json"})
        self.refused({"package.json": "[]"})


@support.slow
class InstalledNodeLicensesTest(InstallTestCase):
    def test_check_judges_the_dependencies_of_a_fresh_install(self):
        target = self.box.base / "node"
        self.install_copy(target, "--preset", "node", "--license-check", "yes", "--yes")
        data = tomllib.loads((target / "ravdo.toml").read_text())
        self.assertEqual(data["commands"]["licenses"], "sh .ravdo/presets/node/node-tool licenses")
        (target / "package.json").write_text(manifest(a="1"))
        entry = {"version": "1.0.0", "license": "GPL-3.0-only"}
        (target / "package-lock.json").write_text(lock({"node_modules/a": entry}))
        done = self.box.ravdo(target, "check")
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertIn("dependency a@1.0.0: license GPL-3.0-only", done.stdout)
        self.assertIn("FAILED: licensing", done.stdout)


if __name__ == "__main__":
    unittest.main()
