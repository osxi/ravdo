"""RV-375: platform exclusions use explicit hosts, including Linux libc variants."""

import importlib.util
import json
import sys
import unittest
from unittest import mock

import support
from test_node_licenses import LicensesTestCase, installed, manifest


def load(name):
    path = support.REPO / "framework/presets/node" / f"{name}.py"
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


with mock.patch.dict(sys.modules):
    sys.modules["other_lockfiles"] = load("other_lockfiles")
    platforms = load("optional_platforms")


LINUX = {"os": "linux", "cpu": "x64", "libc": "glibc"}


def entry(key, resolution, version, deps=None, optional=(), peers=None, extra=""):
    """One entry of a Yarn 4 lockfile; `optional` names dependencies or peers."""
    lines = [f'"{key}":', f"  version: {version}", f'  resolution: "{resolution}"']
    for field, meta, specs in (
        ("dependencies", "dependenciesMeta", deps or {}),
        ("peerDependencies", "peerDependenciesMeta", peers or {}),
    ):
        if specs:
            lines += [f"  {field}:", *(f'    "{n}": "{spec}"' for n, spec in specs.items())]
        if marked := [n for n in specs if n in optional]:
            lines += [f"  {meta}:", *(f'    "{n}":\n      optional: true' for n in marked)]
    return "\n".join([*lines, extra, ""])


def npm(name, wanted, version, deps=None, **more):
    return entry(f"{name}@npm:{wanted}", f"{name}@npm:{version}", version, deps, **more)


def workspace(name, folder, deps, **more):
    at = f"{name}@workspace:{folder}"
    return entry(at, at, "0.0.0-use.local", deps, **more)


def vite_lock(**changes) -> str:
    """Vite with a macOS-only fsevents, whose node-gyp nothing else needs."""
    mac = {"deps": {"node-gyp": "npm:latest"}, "extra": "  conditions: os=darwin"}
    patch = "fsevents@patch:fsevents@npm%3A{}#optional!builtin<compat/fsevents>"
    entries = {
        "app": workspace("app", ".", {"vite": "npm:^7"}),
        "vite": npm(
            "vite",
            "^7",
            "7.0.0",
            {"fsevents": "npm:~2.3.3", "semver": "npm:^6"},
            optional=["fsevents"],
        ),
        "fsevents": npm("fsevents", "~2.3.3", "2.3.3", **mac),
        "patched": entry(
            patch.format("~2.3.3"),
            patch.format("2.3.3") + "::version=2.3.3&hash=abc",
            "2.3.3",
            **mac,
        ),
        "gyp": npm("node-gyp", "latest", "12.0.0", {"semver": "npm:^7"}),
        "semver6": npm("semver", "^6", "6.0.0"),
        "semver7": npm("semver", "^7", "7.0.0"),
    }
    return "\n".join(("__metadata:\n  version: 8\n", *(entries | changes).values()))


class YarnGraphTest(unittest.TestCase):
    """RV-393: what only a package for another system needs is not judged either."""

    FSEVENTS, GYP, SEMVER = ("fsevents", "2.3.3"), ("node-gyp", "12.0.0"), ("semver", "7.0.0")

    def check(self, expected, **changes):
        found = platforms.not_judged("yarn", vite_lock(**changes), {self.FSEVENTS})
        self.assertEqual(found, expected)

    def vite(self, deps=None, optional=(), **more):
        deps = {"fsevents": "npm:~2.3.3"} | (deps or {})
        return npm("vite", "^7", "7.0.0", deps, optional=["fsevents", *optional], **more)

    def test_only_what_nothing_else_needs_is_not_judged(self):
        everything = {self.FSEVENTS, self.GYP, self.SEMVER}
        fewer = {self.FSEVENTS, self.GYP}
        self.check(everything)
        cases = {
            "shared with an installed package": (fewer, {"vite": self.vite({"semver": "npm:^7"})}),
            "needed by another workspace": (
                {self.FSEVENTS},
                {"own": workspace("own", "packages/own", {"node-gyp": "npm:latest"})},
            ),
            "one key with several descriptors": (
                fewer,
                {
                    "vite": self.vite({"semver": "npm:^7.0.0"}),
                    "semver7": npm("semver", "^7, semver@npm:^7.0.0", "7.0.0"),
                },
            ),
            "a dependency cycle": (
                everything,
                {"semver7": npm("semver", "^7", "7.0.0", {"node-gyp": "npm:latest"})},
            ),
            "a missing optional package for this system": (
                fewer,
                {
                    "vite": self.vite({"native": "npm:1"}, optional=["native"]),
                    "native": npm("native", "1", "1.0.0", {"semver": "npm:^7"}),
                },
            ),
            "a stale entry nothing reaches": (everything, {"stale": npm("stale", "1", "1.0.0")}),
            "ranges without npm:, as Yarn 3 writes them": (
                everything,
                {"gyp": npm("node-gyp", "latest", "12.0.0", {"semver": "^7"})},
            ),
        }
        for label, (expected, changes) in cases.items():
            with self.subTest(label):
                self.check(expected, **changes)

    def test_a_required_package_for_another_system_excuses_nothing(self):
        self.check(set(), app=workspace("app", ".", {"vite": "npm:^7", "fsevents": "npm:~2.3.3"}))

    def test_an_excluded_package_nothing_reaches_excuses_only_itself(self):
        self.check({self.FSEVENTS}, app=workspace("app", ".", {}))

    def test_aliases(self):
        alias = entry("sv@npm:semver@^7", "semver@npm:7.0.0", "7.0.0")
        gyp = npm("node-gyp", "latest", "12.0.0", {"sv": "npm:semver@^7"})
        self.check({self.FSEVENTS, self.GYP, self.SEMVER}, gyp=gyp, semver7=alias)
        # The same package under its own name and an alias is one package.
        needed = self.vite({"sv": "npm:semver@^7"})
        self.check({self.FSEVENTS, self.GYP}, vite=needed, alias=alias)

    def test_patches(self):
        spec = "patch:semver@npm%3A^7#./x.patch"
        patched = entry(
            f"semver@{spec}::locator=app%40workspace%3A.",
            "semver@patch:semver@npm%3A7.0.0#./x.patch::version=7.0.0&hash=abc&locator=app",
            "7.0.0",
            {"extra": "npm:1"},
        )
        extra = npm("extra", "1", "1.0.0")
        found = {self.FSEVENTS, self.GYP, self.SEMVER, ("extra", "1.0.0")}
        # The lockfile writes the plain range also where Yarn applies its own patch.
        self.check(found, patched7=patched, extra=extra)
        self.check(
            {self.FSEVENTS, self.GYP},
            patched7=patched,
            extra=extra,
            vite=self.vite({"semver": spec}),
        )

    def test_peers(self):
        fewer, everything = {self.FSEVENTS, self.GYP}, {self.FSEVENTS, self.GYP, self.SEMVER}
        self.check(fewer, vite=self.vite(peers={"semver": "^7"}))
        self.check(everything, vite=self.vite(peers={"semver": "^7"}, optional=["semver"]))
        self.check(everything, vite=self.vite(peers={"absent": "*"}))
        # A peer is not evidence that the excluded package is what needs it.
        self.check(fewer, gyp=npm("node-gyp", "latest", "12.0.0", peers={"semver": "^7"}))

    def test_what_does_not_resolve_is_judged(self):
        # As with `resolutions` in package.json: the lockfile keeps the range that was replaced.
        self.check({self.FSEVENTS, self.GYP}, vite=self.vite({"semver": "npm:^9"}))
        self.check(
            {self.FSEVENTS, self.GYP},
            gyp=npm("node-gyp", "latest", "12.0.0", {"semver": "npm:^9"}),
        )
        self.check({self.FSEVENTS}, vite=self.vite({"gone": "npm:1"}))

    def test_other_lockfiles_keep_the_direct_rule(self):
        for manager, text in (("yarn", "# yarn lockfile v1\n"), ("pnpm", ""), ("bun", "")):
            with self.subTest(manager):
                self.assertEqual(
                    platforms.not_judged(manager, text, {self.FSEVENTS}), {self.FSEVENTS}
                )


class OptionalPlatformsTest(LicensesTestCase):
    def test_what_only_an_excluded_package_needs_under_yarn_4(self):
        files = {
            "package.json": manifest(vite="^7"),
            "yarn.lock": vite_lock(),
            **installed("node_modules/vite", "7.0.0", optionalDependencies={"fsevents": "~2.3.3"}),
            **installed("node_modules/semver", "6.0.0"),
        }

        def unjudged(tree):
            out = self.helper(files | tree, host=LINUX)
            self.assertEqual(out.returncode, 0, out.stderr)
            deps = json.loads(out.stdout)["dependencies"]
            self.assertEqual(
                {d["not_judged"] for d in deps if "not_judged" in d},
                {"optional dependency for another system"},
            )
            return {f"{d['name']}@{d['version']}" for d in deps if "not_judged" in d}

        self.assertEqual(unjudged({}), {"fsevents@2.3.3", "node-gyp@12.0.0", "semver@7.0.0"})
        # A copy that is there is judged, also when it names no license or cannot be read.
        nested = "node_modules/vite/node_modules/semver"
        for tree in (installed(nested, "7.0.0", None), {f"{nested}/package.json": "{"}):
            self.assertEqual(unjudged(tree), {"fsevents@2.3.3", "node-gyp@12.0.0"})

    def test_libc_exclusions_in_all_three_formats(self):
        for required in ("glibc", "musl"):
            locks = {
                "pnpm": "lockfileVersion: '9.0'\npackages:\n  native@1.0.0:\n"
                "    resolution: {integrity: x}\n    cpu: [x64]\n    os: [linux]\n"
                f"    libc: [{required}]\n",
                "bun": json.dumps(
                    {
                        "packages": {
                            "native": [
                                "native@1.0.0",
                                "",
                                {
                                    "os": "linux",
                                    "cpu": "x64",
                                    "libc": required,
                                },
                            ],
                        }
                    }
                ),
                "yarn": '__metadata:\n  version: 8\n"native@npm:1":\n'
                '  version: 1.0.0\n  resolution: "native@npm:1.0.0"\n'
                f"  conditions: os=linux & cpu=x64 & libc={required}\n"
                '"app@workspace:.":\n  version: 0.0.0\n  resolution: "app@workspace:."\n',
            }
            for manager, text in locks.items():
                for actual in ("glibc", "musl", ""):
                    with self.subTest(manager=manager, required=required, actual=actual):
                        current = {"os": "linux", "cpu": "x64", "libc": actual}
                        with mock.patch.object(platforms, "host", return_value=current):
                            found = platforms.other_systems(manager, text)
                        expected = {("native", "1.0.0")} if actual and actual != required else set()
                        self.assertEqual(found, expected)
                        lock = {"pnpm": "pnpm-lock.yaml", "bun": "bun.lock", "yarn": "yarn.lock"}[
                            manager
                        ]
                        files = {"package.json": "{}", lock: text}
                        files |= installed(
                            "node_modules/tool", "1.0.0", optionalDependencies={"native": "1"}
                        )
                        out = self.helper(files, host=current)
                        self.assertEqual(out.returncode, 0, out.stderr)
                        dep = json.loads(out.stdout)["dependencies"][0]
                        self.assertIsNone(dep["license"])
                        if expected:
                            self.assertEqual(
                                dep["not_judged"], "optional dependency for another system"
                            )
                        else:
                            self.assertNotIn("not_judged", dep)

    def test_yarn_cpu_mismatch_is_known_even_with_unknown_libc(self):
        text = '__metadata:\n  version: 8\n"native@npm:1":\n'
        text += '  version: 1.0.0\n  resolution: "native@npm:1.0.0"\n'
        text += "  conditions: os=linux & cpu=arm64 & libc=glibc\n"
        with mock.patch.object(
            platforms, "host", return_value={"os": "linux", "cpu": "x64", "libc": ""}
        ):
            self.assertEqual(platforms.other_systems("yarn", text), {("native", "1.0.0")})

    def test_host_libc_is_certain_and_linux_only(self):
        for os in ("linux", "darwin"):
            for library, expected in (("glibc", "glibc"), ("musl", "musl"), ("", ""), ("libc", "")):
                with self.subTest(os=os, library=library):
                    with (
                        mock.patch.object(platforms.sys, "platform", os),
                        mock.patch.object(platforms.platform, "machine", return_value="x86_64"),
                        mock.patch.object(
                            platforms.platform, "libc_ver", return_value=(library, "1")
                        ),
                    ):
                        self.assertEqual(
                            platforms.host()["libc"], expected if os == "linux" else ""
                        )
