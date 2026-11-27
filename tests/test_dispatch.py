"""Command dispatch (ADR-0005): overrides, built-ins, plugin directories, PATH and config --json.

Every plugin here is a throwaway shell or Python script written into a temp directory.
"""

import contextlib
import io
import json
import os
import signal
import stat
import subprocess
import tomllib
import unittest
from pathlib import Path
from unittest.mock import patch

import support
from ravdo import config, dispatch, doctor, init, plugins, telemetry
from ravdo.telemetry import store

RAVDO = support.REPO / "framework" / "ravdo"


def write_exe(path: Path, body: str, executable: bool = True) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body, encoding="utf-8")
    if executable:
        path.chmod(path.stat().st_mode | stat.S_IXUSR)
    return path


def project(toml: str = '[project]\nname = "demo"\nprefix = "dm"\n') -> Path:
    root = support.mkdtemp()
    (root / "ravdo.toml").write_text(toml, encoding="utf-8")
    return root


SHELL_PLUGIN = """#!/bin/sh
echo "args=$*"
echo "root=$RAVDO_ROOT"
echo "protocol=$RAVDO_PROTOCOL"
echo "config=$RAVDO_CONFIG"
test -f "$RAVDO_CONFIG" && echo "config-exists"
exit 7
"""

PYTHON_PLUGIN = """#!/usr/bin/env python3
import json, os, sys
with open(os.environ["RAVDO_CONFIG"], encoding="utf-8") as fh:
    cfg = json.load(fh)
print(cfg["project"]["name"], cfg["ravdo"]["protocol"], *sys.argv[1:])
"""


class CliRun(unittest.TestCase):
    def setUp(self):
        self.bin = support.mkdtemp()  # a PATH entry of our own

    def ravdo(
        self, root: Path | None, *args: str, cwd: Path | None = None
    ) -> subprocess.CompletedProcess:
        env = {k: v for k, v in os.environ.items() if not k.startswith("RAVDO_")}
        env["PATH"] = f"{self.bin}{os.pathsep}{env.get('PATH', '')}"
        if root is not None:
            env["RAVDO_ROOT"] = str(root)
        return subprocess.run(
            [str(RAVDO), *args],
            cwd=cwd or root or support.mkdtemp(),
            env=env,
            capture_output=True,
            text=True,
        )


class PluginProtocolTest(CliRun):
    @unittest.skipUnless(os.name == "posix", "POSIX signal exit convention")
    def test_signal_death_returns_128_plus_signal_and_records_failure(self):
        root = project()
        write_exe(root / ".ravdo-plugins" / "ravdo-signal", '#!/bin/sh\nkill -TERM "$$"\n')
        out = self.ravdo(root, "signal")
        self.assertEqual(out.returncode, 128 + signal.SIGTERM, out.stderr)
        rows = list(store.Store(root).load(store.TIMINGS).values())
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["name"], "signal")
        self.assertFalse(rows[0]["ok"])

    def test_plugin_and_override_calls_record_elapsed_time_and_result(self):
        for override in (False, True):
            for rc in (0, 7):
                with self.subTest(override=override, rc=rc):
                    root = project(
                        '[commands.override]\nversion = "tools/custom"\n' if override else ""
                    )
                    name = "version" if override else "custom"
                    path = root / ("tools/custom" if override else ".ravdo-plugins/ravdo-custom")
                    write_exe(path, f"#!/bin/sh\nexit {rc}\n")
                    with patch.object(telemetry.time, "monotonic", side_effect=[10.0, 12.5]):
                        result = dispatch.dispatch(name, ["synthetic-argument"], config.load(root))
                    self.assertEqual(result, rc)
                    rows = list(store.Store(root).load(store.TIMINGS).values())
                    self.assertEqual(len(rows), 1)
                    row = rows[0]
                    self.assertEqual(
                        (row["name"], row["seconds"], row["ok"], row["full"]),
                        (name, 2.5, rc == 0, False),
                    )
                    self.assertNotIn(str(path), json.dumps(row))
                    self.assertNotIn("synthetic-argument", json.dumps(row))

    def test_shell_plugin_gets_args_env_and_its_exit_code_is_ravdos(self):
        root = project()
        write_exe(root / ".ravdo-plugins" / "ravdo-hello", SHELL_PLUGIN)
        out = self.ravdo(root, "hello", "a", "b c")
        self.assertEqual(out.returncode, 7, out.stderr)
        lines = out.stdout.splitlines()
        self.assertIn("args=a b c", lines)
        self.assertIn(f"root={root}", lines)
        self.assertIn(f"protocol={plugins.PROTOCOL}", lines)
        self.assertIn("config-exists", lines)
        cfg_path = next(line.split("=", 1)[1] for line in lines if line.startswith("config="))
        self.assertFalse(Path(cfg_path).exists(), "RAVDO_CONFIG must be removed after the call")

    def test_python_plugin_reads_the_resolved_config(self):
        root = project()
        write_exe(root / ".ravdo-plugins" / "ravdo-py", PYTHON_PLUGIN)
        out = self.ravdo(root, "py", "--flag")
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertEqual(out.stdout.strip(), "demo 1 --flag")

    def test_plugin_runs_in_the_callers_directory(self):
        root = project()
        sub = root / "deep"
        sub.mkdir()
        write_exe(root / ".ravdo-plugins" / "ravdo-pwd", "#!/bin/sh\npwd\n")
        out = self.ravdo(root, "pwd", cwd=sub)
        self.assertEqual(Path(out.stdout.strip()).resolve(), sub.resolve())

    def test_missing_plugin_gives_a_clear_error(self):
        root = project()
        out = self.ravdo(root, "nosuch")
        self.assertEqual(out.returncode, 2)
        self.assertIn("unknown command 'nosuch'", out.stderr)
        self.assertIn("ravdo-nosuch", out.stderr)
        self.assertIn(".ravdo-plugins", out.stderr)
        self.assertIn("PATH", out.stderr)

    def test_command_names_with_path_parts_are_never_looked_up(self):
        root = project()
        write_exe(root / "ravdo-x", "#!/bin/sh\necho escaped\n")
        out = self.ravdo(root, "../ravdo-x")
        self.assertEqual(out.returncode, 2)
        self.assertNotIn("escaped", out.stdout)

    def test_non_executable_plugin_is_reported(self):
        root = project()
        write_exe(root / ".ravdo-plugins" / "ravdo-flat", "#!/bin/sh\necho no\n", executable=False)
        out = self.ravdo(root, "flat")
        self.assertEqual(out.returncode, 126)
        self.assertIn("not executable", out.stderr)

    def test_plugins_need_a_project(self):
        write_exe(self.bin / "ravdo-onpath", "#!/bin/sh\necho ran\n")
        out = self.ravdo(None, "onpath")
        self.assertEqual(out.returncode, 1)
        self.assertIn("no ravdo.toml", out.stderr)


class ResolutionOrderTest(CliRun):
    def test_override_beats_builtin_and_only_the_override_runs(self):
        root = project('[commands.override]\nversion = "tools/v.sh"\n')
        write_exe(root / "tools" / "v.sh", '#!/bin/sh\necho overridden "$@"\nexit 3\n')
        out = self.ravdo(root, "version", "x")
        self.assertEqual(out.returncode, 3, out.stderr)
        self.assertEqual(out.stdout.strip(), "overridden x")
        self.assertNotIn(init.version(), out.stdout)

    def test_override_is_per_project(self):
        other = project()
        out = self.ravdo(other, "version")
        self.assertEqual(out.stdout.strip(), init.version())

    def test_override_to_a_missing_file_is_a_clear_error(self):
        root = project('[commands.override]\ndoctor = "tools/gone.sh"\n')
        out = self.ravdo(root, "doctor")
        self.assertEqual(out.returncode, 127)
        self.assertIn("commands.override", out.stderr)
        self.assertIn("tools/gone.sh", out.stderr)

    def test_builtin_beats_plugin_dirs_and_path(self):
        root = project()
        write_exe(root / ".ravdo-plugins" / "ravdo-version", "#!/bin/sh\necho project\n")
        write_exe(self.bin / "ravdo-version", "#!/bin/sh\necho path\n")
        out = self.ravdo(root, "version")
        self.assertEqual(out.stdout.strip(), init.version())

    def test_project_plugin_beats_path_and_path_is_last(self):
        root = project()
        write_exe(self.bin / "ravdo-both", "#!/bin/sh\necho path\n")
        write_exe(self.bin / "ravdo-onlypath", "#!/bin/sh\necho path-only\n")
        write_exe(root / ".ravdo-plugins" / "ravdo-both", "#!/bin/sh\necho project\n")
        self.assertEqual(self.ravdo(root, "both").stdout.strip(), "project")
        self.assertEqual(self.ravdo(root, "onlypath").stdout.strip(), "path-only")

    def test_plugins_dir_moves_the_project_plugin_directory(self):
        root = project('[plugins]\ndir = "tools/plugins"\n')
        write_exe(root / "tools" / "plugins" / "ravdo-moved", "#!/bin/sh\necho moved\n")
        write_exe(root / ".ravdo-plugins" / "ravdo-old", "#!/bin/sh\necho old\n")
        self.assertEqual(self.ravdo(root, "moved").stdout.strip(), "moved")
        old = self.ravdo(root, "old")
        self.assertEqual(old.returncode, 2)
        self.assertIn("tools/plugins", old.stderr)

    def test_find_order_is_project_then_bundled_then_path(self):
        root = project()
        bundled = support.mkdtemp()
        cfg = config.load(root)
        on_path = write_exe(self.bin / "ravdo-t", "#!/bin/sh\n")
        with (
            patch.object(plugins, "BUNDLED", bundled),
            patch.dict("os.environ", {"PATH": str(self.bin)}),
        ):
            self.assertEqual(plugins.find("t", cfg), on_path)
            in_bundle = write_exe(bundled / "ravdo-t", "#!/bin/sh\n")
            self.assertEqual(plugins.find("t", cfg), in_bundle)
            in_project = write_exe(root / ".ravdo-plugins" / "ravdo-t", "#!/bin/sh\n")
            self.assertEqual(plugins.find("t", cfg), in_project)
            self.assertIsNone(plugins.find("absent", cfg))


class BuiltinsTest(CliRun):
    def test_every_builtin_is_in_the_table(self):
        for name in (
            "version",
            "init",
            "doctor",
            "config",
            "ready",
            "backlog",
            "records",
            "resume",
            "telemetry",
            "scan",
            "spelling",
            "hotspots",
            "check",
            "format",
            "lint",
            "test",
            "run",
            "shot",
            "smoke",
        ):
            self.assertIn(name, dispatch.BUILTINS)

    def test_version_and_help_work_without_a_project(self):
        out = self.ravdo(None, "version")
        self.assertEqual((out.returncode, out.stdout.strip()), (0, init.version()))
        self.assertIn("usage: ravdo", self.ravdo(None, "--help").stdout)

    def test_project_commands_still_need_a_project(self):
        out = self.ravdo(None, "doctor")
        self.assertEqual(out.returncode, 1)
        self.assertIn("no ravdo.toml", out.stderr)

    def test_smoke_runs_the_configured_command_outside_check(self):
        root = project('[commands]\nsmoke = "echo smoked"\n')
        out = self.ravdo(root, "smoke")
        self.assertEqual((out.returncode, out.stdout.strip()), (0, "smoked"))

    def test_smoke_without_a_command_says_how_to_configure_it(self):
        out = self.ravdo(project(), "smoke")
        self.assertEqual(out.returncode, 2)
        self.assertIn("no 'smoke' command in ravdo.toml [commands]", out.stderr)

    def test_passthrough_still_runs_the_project_command(self):
        root = project('[commands]\nlint = "echo linted"\n')
        out = self.ravdo(root, "lint")
        self.assertEqual((out.returncode, out.stdout.strip()), (0, "linted"))

    def test_test_help_prints_usage_without_starting_the_suite(self):
        for flag in ("--help", "-h"):
            for options in ((), ("--full", "--jobs", "2")):
                with self.subTest(flag=flag, options=options):
                    root = project(
                        '[commands]\ntest = "echo fast > suite-started"\n'
                        'test_full = "echo full > suite-started"\n'
                    )
                    out = self.ravdo(root, "test", *options, flag)
                    self.assertFalse((root / "suite-started").exists())
                    self.assertEqual(out.returncode, 0, out.stderr)
                    self.assertIn("usage: ravdo test", out.stdout)
                    self.assertIn("--full", out.stdout)
                    self.assertIn("--jobs", out.stdout)
                    self.assertEqual(out.stderr, "")

    def test_test_help_works_without_a_configured_suite(self):
        out = self.ravdo(project(), "test", "--help")
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn("usage: ravdo test", out.stdout)

    def test_test_still_forwards_arguments_and_selects_the_suite(self):
        root = project('[commands]\ntest = "tools/fast"\ntest_full = "tools/full"\n')
        for mode in ("fast", "full"):
            write_exe(root / "tools" / mode, f'#!/bin/sh\necho {mode} "$RAVDO_JOBS" "$@"\n')
            options = ("--full",) if mode == "full" else ()
            with self.subTest(mode=mode):
                out = self.ravdo(root, "test", *options, "--jobs", "2", "synthetic-module")
                self.assertEqual(out.returncode, 0, out.stderr)
                self.assertEqual(out.stdout.strip(), f"{mode} 2 synthetic-module")


class ConfigJsonTest(CliRun):
    TOML = (
        '[project]\nname = "demo"\nprefix = "dm"\nborn = 2026-01-02\n'
        '[commands.override]\nzeta = "z"\nalpha = "a"\n[plugins]\ndir = "p"\n'
    )

    def test_config_json_round_trips_ravdo_toml(self):
        root = project(self.TOML)
        out = self.ravdo(root, "config", "--json")
        self.assertEqual(out.returncode, 0, out.stderr)
        with (root / "ravdo.toml").open("rb") as fh:
            expected = config.merge(config.DEFAULTS, tomllib.load(fh))
        expected["project"]["born"] = "2026-01-02"
        self.assertEqual(json.loads(out.stdout), expected)

    def test_config_json_is_deterministic_and_sorted(self):
        root = project(self.TOML)
        first, second = (
            self.ravdo(root, "config", "--json").stdout,
            self.ravdo(root, "config", "--json").stdout,
        )
        self.assertEqual(first, second)
        self.assertEqual(first, json.dumps(json.loads(first), sort_keys=True, indent=2) + "\n")

    def test_config_rejects_unknown_arguments(self):
        out = self.ravdo(project(), "config", "--yaml")
        self.assertEqual(out.returncode, 2)
        self.assertIn("usage: ravdo config --json", out.stderr)


class DoctorPluginLineTest(unittest.TestCase):
    def test_self_mode_reports_ruff_as_optional_developer_tool(self):
        root = project('[ravdo]\nmode = "self"\n[project]\nname = "demo"\n')
        (root / ".ravdo").mkdir()
        for available in (True, False):
            with (
                self.subTest(available=available),
                patch("importlib.util.find_spec", return_value=object() if available else None),
            ):
                rc, out = self.doctor(root)
                self.assertEqual(rc, 0, out)
                self.assertIn("info    ruff", out)
                self.assertIn("available" if available else "not installed", out)
                self.assertIn("dev-only; requirements-dev.txt", out)
                self.assertIn("doctor: clean", out)

    def test_installed_projects_do_not_probe_or_report_ruff(self):
        root = project()
        (root / ".ravdo").mkdir()
        with patch("importlib.util.find_spec") as probe:
            rc, out = self.doctor(root)
        self.assertEqual(rc, 0, out)
        self.assertNotIn("ruff", out)
        probe.assert_not_called()

    def doctor(self, root: Path) -> tuple[int, str]:
        cfg = config.load(root)
        buf = io.StringIO()
        bundled = support.mkdtemp()
        # Doctor only inspects selected executables; it must not invoke them.
        write_exe(bundled / "ravdo-records-markdown-files", "#!/bin/sh\nexit 1\n")
        write_exe(bundled / "ravdo-telemetry-jsonl", "#!/bin/sh\nexit 1\n")
        write_exe(bundled / "ravdo-launcher-herdr", "#!/bin/sh\nexit 1\n")
        write_exe(bundled / "ravdo-release-local", "#!/bin/sh\nexit 1\n")
        write_exe(bundled / "ravdo-monitor-herdr", "#!/bin/sh\nexit 1\n")
        write_exe(bundled / "ravdo-notifier-stdout", "#!/bin/sh\nexit 1\n")
        with (
            contextlib.redirect_stdout(buf),
            patch.object(plugins, "BUNDLED", bundled),
        ):
            rc = doctor.main(cfg, frozenset(dispatch.BUILTINS))
        return rc, buf.getvalue()

    def test_doctor_lists_plugins_and_overrides(self):
        root = project('[project]\nname = "demo"\n[commands.override]\nscan = "tools/scan.sh"\n')
        (root / ".ravdo").mkdir()
        write_exe(root / "tools" / "scan.sh", "#!/bin/sh\n")
        write_exe(root / ".ravdo-plugins" / "ravdo-hello", "#!/bin/sh\n")
        write_exe(root / ".ravdo-plugins" / "ravdo-check", "#!/bin/sh\n")
        rc, out = self.doctor(root)
        self.assertIn("plugins: ravdo-check (.ravdo-plugins), ravdo-hello (.ravdo-plugins)", out)
        self.assertIn("ok      override scan -> tools/scan.sh", out)
        self.assertIn("ravdo-check is shadowed by the built-in", out)
        self.assertIn(f"protocol {plugins.PROTOCOL}", out)
        self.assertEqual(rc, 0, out)

    def test_doctor_flags_a_broken_override(self):
        root = project('[project]\nname = "demo"\n[commands.override]\nscan = "tools/gone.sh"\n')
        (root / ".ravdo").mkdir()
        rc, out = self.doctor(root)
        self.assertIn("MISSING override scan -> tools/gone.sh", out)
        self.assertIn("ravdo-records-markdown-files (.ravdo/plugins)", out)
        self.assertEqual(rc, 1)


class PluginDocTest(unittest.TestCase):
    def test_contract_is_documented(self):
        body = (support.REPO / "framework" / "docs" / "process" / "plugins.md").read_text(
            encoding="utf-8"
        )
        for phrase in (
            "RAVDO_ROOT",
            "RAVDO_PROTOCOL",
            "RAVDO_CONFIG",
            "config --json",
            "[commands.override]",
            "[plugins]",
            ".ravdo-plugins/",
            ".ravdo/plugins/",
            "PATH",
            "exit code",
            "Windows",
            "protocol = 1",
        ):
            self.assertIn(phrase, body)


if __name__ == "__main__":
    unittest.main()
