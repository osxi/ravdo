"""RV-375: platform exclusions use explicit hosts, including Linux libc variants."""

import importlib.util
import json
import sys
from unittest import mock

import support
from test_node_licenses import LicensesTestCase, installed


def load(name):
    path = support.REPO / "framework/presets/node" / f"{name}.py"
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


with mock.patch.dict(sys.modules):
    sys.modules["other_lockfiles"] = load("other_lockfiles")
    platforms = load("optional_platforms")


class OptionalPlatformsTest(LicensesTestCase):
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
