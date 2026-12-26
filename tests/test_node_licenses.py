"""PRE-007: the Node preset reports each locked dependency's declared license."""

import json
import subprocess
import sys
import tomllib
import unittest

import support
from test_install import InstallTestCase

HELPER = support.REPO / "framework" / "presets" / "node" / "node-tool"


def lock(packages: dict) -> str:
    return json.dumps({"lockfileVersion": 3, "packages": {"": {"name": "app"}, **packages}})


def manifest(**deps) -> str:
    return json.dumps({"name": "app", "dependencies": deps})


def installed(folder: str, version: str, license="MIT", **extra) -> dict[str, str]:
    """The file an install leaves for a package in `folder`."""
    name = folder.rsplit("node_modules/", 1)[1]
    body = {"name": name, "version": version, "license": license, **extra}
    return {f"{folder}/package.json": json.dumps(body)}


class LicensesTestCase(InstallTestCase):
    def helper(self, files: dict[str, str], host: dict | None = None):
        root = self.box.base / f"proj-{len(list(self.box.base.iterdir()))}"
        for name, body in files.items():
            (root / name).parent.mkdir(parents=True, exist_ok=True)
            (root / name).write_text(body)
        command = ["sh", str(HELPER), "licenses"]
        if host is not None:
            manager = next(
                pm
                for pm, lock in (
                    ("pnpm", "pnpm-lock.yaml"),
                    ("yarn", "yarn.lock"),
                    ("bun", "bun.lock"),
                )
                if lock in files
            )
            script = (
                "import json, runpy, sys; sys.path.insert(0, sys.argv[1]); "
                "import optional_platforms; current = json.loads(sys.argv[2]); "
                "optional_platforms.host = lambda: current; "
                "sys.argv = [sys.argv[1] + '/dependency_licenses.py', sys.argv[3]]; "
                "runpy.run_path(sys.argv[0], run_name='__main__')"
            )
            command = [
                sys.executable,
                "-B",
                "-c",
                script,
                str(HELPER.parent),
                json.dumps(host),
                manager,
            ]
        return subprocess.run(command, cwd=root, capture_output=True, text=True)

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


class NodeLicensesTest(LicensesTestCase):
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

    def test_what_it_cannot_read_is_refused(self):
        v1 = json.dumps({"lockfileVersion": 1, "dependencies": {}})
        for body in (v1, "{not json", "[]", '{"packages": []}', lock({"node_modules/a": 3})):
            with self.subTest(body):
                self.refused({"package.json": "{}", "package-lock.json": body})
        self.refused({"package.json": "{not json"})
        self.refused({"package.json": "[]"})


PNPM = """lockfileVersion: '9.0'

settings:
  autoInstallPeers: true

overrides:
  x: '*'

importers:

  .:
    dependencies:
      '@scope/b':
        specifier: ^2
        version: 2.0.0(a@1.0.0)
      a:
        specifier: ^1
        version: 1.0.0

packages:

  '@scope/b@2.0.0':
    resolution: {integrity: sha512-x==}
    engines: {node: '>=18'}
    deprecated: |-
      Use something: else

      packages: not a key
    peerDependencies:
      a: '*'

  a@1.0.0:
    resolution: {integrity: sha512-y==}
    cpu: [x64]

  own@file:packages/own:
    resolution: {directory: packages/own, type: directory}

  g@https://codeload.example.com/u/g/tar.gz/abc:
    resolution: {tarball: https://codeload.example.com/u/g/tar.gz/abc}
    version: 3.0.0

snapshots:

  '@scope/b@2.0.0(a@1.0.0)':
    dependencies:
      a: 1.0.0

  a@1.0.0: {}
"""

ALIAS = "      alias:\n        specifier: npm:a@1\n        version: a@1.0.0"

CLASSIC = """# THIS IS AN AUTOGENERATED FILE. DO NOT EDIT THIS FILE DIRECTLY.
# yarn lockfile v1


"@scope/b@^2", "@scope/b@^2.0.0":
  version "2.0.0"
  resolved "https://registry.example.com/b.tgz#abc"
  integrity sha512-x==
  dependencies:
    a "^1"

a@^1:
  version "1.0.0"
  resolved "https://registry.example.com/a.tgz#abc"

"alias@npm:@scope/real@^4":
  version "4.0.0"

"linked@link:./linked":
  version "0.0.0"
  uid ""
"""

BERRY = """# This file is generated by running "yarn install" inside your project.
# Manual changes might be lost - proceed with caution!

__metadata:
  version: 8
  cacheKey: 10c0

"@scope/b@npm:^2, @scope/b@npm:^2.0.0":
  version: 2.0.0
  resolution: "@scope/b@npm:2.0.0"
  dependencies:
    a: "npm:^1"
  checksum: 10c0/abc
  languageName: node
  linkType: hard

"a@npm:^1":
  version: 1.0.0
  resolution: "a@npm:1.0.0"
  conditions: os=linux & cpu=x64
  languageName: node
  linkType: hard

"a@patch:a@npm%3A^1#~builtin<compat/a>":
  version: 1.0.0
  resolution: "a@patch:a@npm%3A1.0.0#~builtin<compat/a>::version=1.0.0&hash=abc"
  languageName: node
  linkType: hard

"alias@npm:real@^4":
  version: 4.0.0
  resolution: "real@npm:4.0.0"
  languageName: node
  linkType: hard

"app@workspace:.":
  version: 0.0.0-use.local
  resolution: "app@workspace:."
  dependencies:
    "@scope/b": "npm:^2"
    a: "npm:^1"
    alias: "npm:real@^4"
  languageName: unknown
  linkType: soft
"""

BUN = """{
  "lockfileVersion": 1,
  "workspaces": {
    "": {
      "name": "app",
      "dependencies": { "a": "^1", "own": "workspace:*", },
    },
    "packages/own": { "name": "own", },
  },
  "packages": {
    "@scope/b": ["@scope/b@2.0.0", "", { "peerDependencies": { "a": "*" } }, "sha512-,]"],

    "a": ["a@1.0.0", "", { "os": "linux" }, "sha512-y=="],

    "alias": ["real@4.0.0", "", {}, "sha512-z=="],

    "alias/a": ["a@2.0.0", "", {}, "sha512-z=="],

    "own": ["own@workspace:packages/own"],
  }
}
"""


class OtherLockfilesTest(LicensesTestCase):
    """pnpm, yarn and bun locks name no license: the installed packages do (RV-369)."""

    @support.slow
    def test_absent_optional_packages_are_reported_without_a_license_judgment(self):
        locks = {
            "pnpm-lock.yaml": "lockfileVersion: '9.0'\npackages:\n  tool@1.0.0:\n"
            "    resolution: {integrity: x}\n  other-system@2.0.0:\n"
            "    resolution: {integrity: y}\n    os: [other]\n",
            "yarn.lock": '__metadata:\n  version: 8\n"app@workspace:.":\n'
            '  version: 0.0.0\n  resolution: "app@workspace:."\n'
            '"tool@npm:1":\n  version: 1.0.0\n  resolution: "tool@npm:1.0.0"\n'
            '"other-system@npm:2":\n  version: 2.0.0\n'
            '  resolution: "other-system@npm:2.0.0"\n  conditions: os=other & cpu=x64\n',
            "bun.lock": json.dumps(
                {
                    "packages": {
                        "tool": ["tool@1.0.0", "", {}],
                        "other-system": ["other-system@2.0.0", "", {"os": "other"}],
                    }
                }
            ),
        }
        for name, body in locks.items():
            with self.subTest(name):
                files = {"package.json": "{}", name: body}
                files |= installed(
                    "node_modules/tool", "1.0.0", optionalDependencies={"other-system": "2"}
                )
                out = self.helper(files)
                self.assertEqual(out.returncode, 0, out.stderr)
                deps = json.loads(out.stdout)["dependencies"]
                other = next(d for d in deps if d["name"] == "other-system")
                self.assertEqual(other["not_judged"], "optional dependency for another system")
                # A required reference or any installed copy must still be judged.
                for tree in (
                    installed(
                        "node_modules/tool",
                        "1.0.0",
                        dependencies={"other-system": "2"},
                        optionalDependencies={"other-system": "2"},
                    ),
                    installed("node_modules/other-system", "2.0.0", None),
                    installed("node_modules/other-system", "2.0.0", "GPL-3.0"),
                    installed("node_modules/other-system", "1.0.0"),
                ):
                    checked = json.loads(self.helper(files | tree).stdout)["dependencies"]
                    self.assertNotIn(
                        "not_judged", next(d for d in checked if d["name"] == "other-system")
                    )
                # Missing platform evidence is still unknown, even for an optional package.
                body = (
                    body.replace("os: [other]", "os: [any]")
                    .replace("os=other & cpu=x64", "unknown=other")
                    .replace('"os": "other"', '"os": "any"')
                )
                checked = json.loads(self.helper(files | {name: body}).stdout)["dependencies"]
                self.assertNotIn(
                    "not_judged", next(d for d in checked if d["name"] == "other-system")
                )
                required = json.dumps({"dependencies": {"other-system": "2"}})
                for tree in (
                    {"package.json": required},
                    {
                        "package.json": '{"workspaces": ["packages/*"]}',
                        "packages/own/package.json": required,
                    },
                ):
                    out = self.helper(files | tree)
                    if out.returncode:
                        self.assertIn("does not list other-system", out.stderr)
                    else:
                        checked = json.loads(out.stdout)["dependencies"]
                        self.assertNotIn(
                            "not_judged", next(d for d in checked if d["name"] == "other-system")
                        )

    def test_yarn_supported_condition_alternatives_are_still_unknown(self):
        for condition in ("os=linux", "os=other | os=linux", "(os=other)", "libc=glibc"):
            with self.subTest(condition):
                body = BERRY.replace("os=linux & cpu=x64", condition)
                files = {"package.json": "{}", "yarn.lock": body}
                files |= installed("node_modules/tool", "1", optionalDependencies={"a": "1"})
                out = self.helper(files, host={"os": "linux", "cpu": "x64", "libc": "glibc"})
                self.assertEqual(out.returncode, 0, out.stderr)
                dep = next(d for d in json.loads(out.stdout)["dependencies"] if d["name"] == "a")
                self.assertIsNone(dep["license"])
                self.assertNotIn("not_judged", dep)

    def test_yarn_classic_has_no_platform_evidence_so_missing_optional_is_unknown(self):
        files = {
            "package.json": "{}",
            "yarn.lock": '# yarn lockfile v1\ntool@1:\n  version "1.0.0"\n'
            'other-system@2:\n  version "2.0.0"\n',
        }
        files |= installed("node_modules/tool", "1.0.0", optionalDependencies={"other-system": "2"})
        self.assertEqual(
            self.found(files), [("other-system", "2.0.0", None), ("tool", "1.0.0", "MIT")]
        )

    def test_pnpm(self):
        store = "node_modules/.pnpm"
        files = {
            "package.json": manifest(a="^1", **{"@scope/b": "^2"}),
            "pnpm-lock.yaml": PNPM,
            **installed(f"{store}/a@1.0.0/node_modules/a", "1.0.0"),
            **installed(
                f"{store}/@scope+b@2.0.0_a@1.0.0/node_modules/@scope/b", "2.0.0", "GPL-3.0"
            ),
            **installed(f"{store}/g@https+++x/node_modules/g", "3.0.0", "ISC"),
        }
        expected = [("@scope/b", "2.0.0", "GPL-3.0"), ("a", "1.0.0", "MIT"), ("g", "3.0.0", "ISC")]
        self.assertEqual(self.found(files), expected)

    def test_older_pnpm_lockfiles(self):
        entry = "    resolution: {integrity: sha512-x==}\n"
        five = (
            "lockfileVersion: 5.4\nspecifiers:\n  s_d: 1\ndependencies:\n  s_d: 1.0.0\npackages:\n"
            f"  /s_d/1.0.0:\n{entry}  /@s/b/2.0.0_@babel+core@7.0.0:\n{entry}"
            f"  github.com/u/g/abc:\n{entry}    name: g\n    version: 3.0.0\n"
        )
        six = (
            "lockfileVersion: '6.0'\ndependencies:\n  s_d:\n    specifier: 1\n    version: 1.0.0\n"
            f"packages:\n  /s_d@1.0.0:\n{entry}  /@s/b@2.0.0(@babel/core@7.0.0):\n{entry}"
            f"  github.com/u/g/abc:\n{entry}    name: g\n    version: 3.0.0\n"
        )
        for lockfile in (five, six):
            with self.subTest(lockfile[:22]):
                files = {
                    "package.json": manifest(s_d="1"),
                    "pnpm-lock.yaml": lockfile,
                    **installed("node_modules/s_d", "1.0.0"),
                }
                expected = [("@s/b", "2.0.0", None), ("g", "3.0.0", None), ("s_d", "1.0.0", "MIT")]
                self.assertEqual(self.found(files), expected)

    def test_a_long_pnpm_key_is_read(self):
        lockfile = (
            "lockfileVersion: '6.0'\npackages:\n  ? /a@1.0.0(b@1.0.0)\n"
            "  : resolution: {integrity: sha512-x==}\n    dev: false\n"
        )
        files = {"package.json": "{}", "pnpm-lock.yaml": lockfile}
        files |= installed("node_modules/a", "1.0.0")
        self.assertEqual(self.found(files), [("a", "1.0.0", "MIT")])

    def test_yarn_classic(self):
        files = {
            "package.json": json.dumps(
                {
                    "dependencies": {"a": "^1", "@scope/b": "^2", "linked": "link:./linked"},
                    "devDependencies": {"alias": "npm:@scope/real@^4", "own": "*"},
                    "workspaces": ["packages/*"],
                }
            ),
            "yarn.lock": CLASSIC,
            "packages/own/package.json": '{"name": "own"}',
            **installed("node_modules/a", "1.0.0"),
            # yarn puts a second version beside the workspace that needs it
            **installed("packages/own/node_modules/@scope/b", "2.0.0", "ISC"),
            **installed("node_modules/alias", "4.0.0", name="@scope/real"),
        }
        expected = [
            ("@scope/b", "2.0.0", "ISC"),
            ("@scope/real", "4.0.0", "MIT"),
            ("a", "1.0.0", "MIT"),
        ]
        self.assertEqual(self.found(files), expected)

    def test_yarn_berry(self):
        files = {
            "package.json": manifest(a="^1", alias="npm:real@^4", **{"@scope/b": "^2"}),
            "yarn.lock": BERRY,
            **installed("node_modules/a", "1.0.0"),
            **installed("node_modules/@scope/b", "2.0.0", "ISC"),
            **installed("node_modules/alias", "4.0.0", name="real"),
        }
        expected = [("@scope/b", "2.0.0", "ISC"), ("a", "1.0.0", "MIT"), ("real", "4.0.0", "MIT")]
        self.assertEqual(self.found(files), expected)

    def test_bun(self):
        files = {
            "package.json": manifest(a="^1", own="workspace:*"),
            "bun.lock": BUN,
            **installed("node_modules/a", "1.0.0"),
            **installed("node_modules/alias", "4.0.0", name="real"),
            **installed("node_modules/alias/node_modules/a", "2.0.0", "GPL-3.0"),
            **installed("node_modules/.bun/@scope+b@2.0.0/node_modules/@scope/b", "2.0.0", "ISC"),
        }
        expected = [
            ("@scope/b", "2.0.0", "ISC"),
            ("a", "1.0.0", "MIT"),
            ("a", "2.0.0", "GPL-3.0"),
            ("real", "4.0.0", "MIT"),
        ]
        self.assertEqual(self.found(files), expected)

    def one(self, *trees: dict[str, str]) -> list[tuple]:
        """What is found for a project that locks only a@1.0.0, with these files installed."""
        lockfile = '# yarn lockfile v1\n\na@^1:\n  version "1.0.0"\n'
        files = {"package.json": manifest(a="^1"), "yarn.lock": lockfile}
        for tree in trees:
            files |= tree
        return self.found(files)

    def test_a_license_is_unknown_unless_the_locked_version_is_installed(self):
        other = installed("node_modules/other", "1.0.0")
        unknown = [("a", "1.0.0", None)]
        self.assertEqual(self.one(other), unknown)
        self.assertEqual(self.one(installed("node_modules/a", "1.0.1")), unknown)
        self.assertEqual(self.one(installed("node_modules/a", "1.0.0", {"type": "MIT"})), unknown)
        broken = {"node_modules/a/package.json": "{not json"}
        self.assertEqual(self.one(broken), unknown)
        # A folder a package ships for its own tests is not an installed package.
        fixture = {"node_modules/other/test/a/package.json": '{"name": "a", "version": "1.0.0"}'}
        self.assertEqual(self.one(other, fixture), unknown)

    def test_copies_that_disagree_are_all_judged(self):
        copies = [
            installed("node_modules/a", "1.0.0"),
            installed("node_modules/b/node_modules/a", "1.0.0", "GPL-3.0"),
        ]
        self.assertEqual(self.one(*copies), [("a", "1.0.0", "GPL-3.0"), ("a", "1.0.0", "MIT")])

    def test_packages_bundled_in_a_dependency_are_reported(self):
        found = self.one(
            installed("node_modules/a", "1.0.0", bundledDependencies=["in"]),
            installed("node_modules/a/node_modules/in", "5.0.0", "GPL-3.0"),
            installed("node_modules/a/node_modules/in/node_modules/deep", "6.0.0"),
        )
        self.assertEqual(
            found, [("a", "1.0.0", "MIT"), ("deep", "6.0.0", "MIT"), ("in", "5.0.0", "GPL-3.0")]
        )

    def test_a_layout_it_cannot_list_is_refused(self):
        locks = {"pnpm-lock.yaml": PNPM, "yarn.lock": BERRY, "bun.lock": BUN}
        for name, body in locks.items():
            with self.subTest(name):
                files = {"package.json": "{}", name: body}
                self.assertIn("install", self.refused(files))  # nothing is installed
                files |= installed("node_modules/a", "1.0.0")
                self.assertIn("Plug'n'Play", self.refused({**files, ".pnp.cjs": ""}))
        self.assertIn("bun.lockb", self.refused({"package.json": "{}", "bun.lockb": ""}))

    def test_a_lockfile_that_misses_a_declared_dependency_is_refused(self):
        locks = {"pnpm-lock.yaml": PNPM, "bun.lock": BUN}
        for name, body in [*locks.items(), ("yarn.lock", BERRY), ("yarn.lock", CLASSIC)]:
            with self.subTest(name):
                files = {"package.json": manifest(added="1"), name: body}
                files |= installed("node_modules/a", "1.0.0")
                self.assertIn("does not list added", self.refused(files))

    def test_a_lockfile_that_lost_a_package_entry_is_refused(self):
        a = "  a@1.0.0:\n    resolution: {integrity: sha512-y==}\n    cpu: [x64]\n\n"
        berry = BERRY.replace('"a@npm:^1":', '"z@npm:^1":').replace('"a@patch:', '"z@patch:')
        no_packages = PNPM[: PNPM.index("packages:\n\n")]
        five = "lockfileVersion: 5.4\ndependencies:\n  a: 1.0.0\n"
        bodies = [
            ("pnpm-lock.yaml", PNPM.replace(a, "")),
            ("pnpm-lock.yaml", PNPM.replace(a, "").replace("  a@1.0.0: {}\n", "")),
            ("pnpm-lock.yaml", no_packages),
            ("pnpm-lock.yaml", five),
            ("yarn.lock", berry),
        ]
        for name, body in bodies:
            with self.subTest(name, body=body[-60:]):
                files = {"package.json": manifest(a="^1"), name: body}
                self.refused({**files, **installed("node_modules/a", "1.0.0")})
        # A linked sibling has no entry of its own, and an alias goes by its target.
        linked = "lockfileVersion: '9.0'\nimporters:\n  .:\n    dependencies:\n      own:\n"
        linked += "        specifier: workspace:*\n        version: link:packages/own\n"
        files = {"package.json": manifest(own="workspace:*"), "pnpm-lock.yaml": linked}
        self.assertEqual(self.found(files), [])
        alias = PNPM.replace("      a:\n        specifier: ^1\n        version: 1.0.0", ALIAS)
        files = {"package.json": manifest(alias="npm:a@1"), "pnpm-lock.yaml": alias}
        files |= installed("node_modules/a", "1.0.0")
        self.assertIn(("a", "1.0.0", "MIT"), self.found(files))

    def test_no_dependencies_need_no_install(self):
        locks = {
            "pnpm-lock.yaml": "lockfileVersion: '9.0'\n\nimporters:\n\n  .: {}\n",
            "yarn.lock": "# yarn lockfile v1\n\n\n",
            "bun.lock": '{"lockfileVersion": 1, "workspaces": {"": {}}, "packages": {}}',
        }
        for name, body in locks.items():
            with self.subTest(name):
                self.assertEqual(self.found({"package.json": "{}", name: body}), [])

    def test_a_lockfile_it_cannot_read_is_refused(self):
        pnpm = "lockfileVersion: '9.0'\npackages:\n"
        bodies = [
            ("pnpm-lock.yaml", ""),
            ("pnpm-lock.yaml", PNPM.replace("'9.0'", "'10.0'")),
            ("pnpm-lock.yaml", f"---\n{PNPM}---\n{PNPM}"),
            ("pnpm-lock.yaml", f"<<<<<<< HEAD\n{PNPM}"),
            ("pnpm-lock.yaml", pnpm + "  - a@1.0.0\n"),
            ("pnpm-lock.yaml", pnpm + "  a@1.0.0: {}\n"),
            ("pnpm-lock.yaml", pnpm + "  nonsense:\n    dev: true\n"),
            ("pnpm-lock.yaml", pnpm + "  a@1.0.0:\n    dev: true\n  a@1.0.0:\n    dev: true\n"),
            ("pnpm-lock.yaml", pnpm + "  a@1.0.0:\n    dev: true\n   b@1.0.0:\n    dev: true\n"),
            ("yarn.lock", ""),
            ("yarn.lock", '# yarn lockfile v1\na@^1:\n  resolved "x"\n'),
            ("yarn.lock", '# yarn lockfile v1\n<<<<<<< HEAD\na@^1:\n  version "1"\n'),
            ("yarn.lock", BERRY.replace('resolution: "a@npm:1.0.0"', "x: y")),
            ("yarn.lock", BERRY.replace("app@workspace:.", "app@workspace:other")),
            ("bun.lock", ""),
            ("bun.lock", "[]"),
            ("bun.lock", '{"packages": []}'),
            ("bun.lock", '{"packages": {"a": "a@1.0.0"}}'),
            ("bun.lock", '{"packages": {"a": ["a"]}}'),
        ]
        for name, body in bodies:
            with self.subTest(name, body=body[:60]):
                files = {"package.json": "{}", name: body}
                files |= installed("node_modules/a", "1.0.0")
                self.assertIn(f"cannot read {name}", self.refused(files))


@support.slow
class InstalledNodeLicensesTest(InstallTestCase):
    def test_check_prints_the_unjudged_optional_package_on_every_run(self):
        target = self.box.base / "optional"
        self.install_copy(target, "--preset", "node", "--license-check", "yes", "--yes")
        (target / "package.json").write_text(manifest(tool="1"))
        (target / "pnpm-lock.yaml").write_text(
            "lockfileVersion: '9.0'\nimporters:\n  .:\n    dependencies:\n"
            "      tool:\n        version: 1.0.0\npackages:\n"
            "  tool@1.0.0:\n    resolution: {integrity: x}\n"
            "  other-system@2.0.0:\n    resolution: {integrity: y}\n    os: [other]\n"
        )
        for name, body in installed(
            "node_modules/tool", "1.0.0", optionalDependencies={"other-system": "2"}
        ).items():
            (target / name).parent.mkdir(parents=True)
            (target / name).write_text(body)
        for _ in range(2):
            done = self.box.ravdo(target, "check")
            self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
            self.assertIn(
                "other-system@2.0.0: not judged: optional dependency for another system",
                done.stdout,
            )
            self.assertNotIn("ravdo-skip:", done.stdout)

    def test_check_judges_the_dependencies_a_pnpm_project_installed(self):
        target = self.box.base / "pnpm"
        self.install_copy(target, "--preset", "node", "--license-check", "yes", "--yes")
        (target / "package.json").write_text(manifest(a="^1"))
        (target / "pnpm-lock.yaml").write_text(PNPM)
        store = "node_modules/.pnpm/a@1.0.0/node_modules/a"
        for name, body in installed(store, "1.0.0", "GPL-3.0-only").items():
            (target / name).parent.mkdir(parents=True)
            (target / name).write_text(body)
        done = self.box.ravdo(target, "check")
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertIn("dependency a@1.0.0: license GPL-3.0-only", done.stdout)
        self.assertIn("dependency @scope/b@2.0.0: license unknown", done.stdout)
        self.assertIn("FAILED: licensing", done.stdout)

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
