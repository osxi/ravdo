"""PRE-002: the bundled Godot preset installs into a project.godot fixture and check runs it."""

import os
import shutil
import stat
import subprocess
import sys
import tarfile
import tomllib
import unittest

import support
from ravdo import config, init
from test_install import InstallTestCase

FAKE = '#!/bin/sh\n[ "${1:-}" != --version ] || exit 0\necho "$(basename "$0") $*" >> "$FAKE_LOG"\n'
CATEGORIES = {"GP", "UX", "AR", "AU", "CT", "AC", "DS", "EN", "HU"}


def vendor_gdunit4(project):
    """A stand-in for the addon, in the project before init, as a real one would be."""
    vendored = project / "addons" / "gdUnit4"
    vendored.mkdir(parents=True)
    # What a real GdUnit4 carries: an author address and a path in a comment (RV-294).
    (vendored / "vendored.gd").write_text(
        "extends Node\n# maintainer: dev" + "@vendor.test\n# see /home/" + "builder/src/x.gd\n"
    )
    (vendored / "bin").mkdir()
    (vendored / "bin" / "GdUnitCmdTool.gd").write_text("extends SceneTree\n")


class GodotPresetTest(InstallTestCase):
    def setUp(self):
        super().setUp()
        self.log = self.box.base / "calls.log"
        bin_dir = self.box.base / "fakebin"
        bin_dir.mkdir()
        for name in ("godot", "gdlint", "gdformat"):
            (bin_dir / name).write_text(FAKE)
            (bin_dir / name).chmod(stat.S_IRWXU)
        self.box.env["PATH"] = f"{bin_dir}:{self.box.env['PATH']}"
        self.box.env["FAKE_LOG"] = str(self.log)
        self.target = self.box.base / "godot"
        self.done = self.install_copy(  # one install for the module (RV-350)
            self.target,
            "--yes",
            "--allow-dirty",
            fixture="godot",
            built_as="godot",
            prepare=vendor_gdunit4,
        )
        self.data = tomllib.loads((self.target / "ravdo.toml").read_text())

    def calls(self):
        return self.log.read_text().splitlines() if self.log.exists() else []

    def test_installs_with_game_categories_and_playtest_debt(self):
        self.assertEqual(self.data["project"]["stack"], "godot")
        self.assertEqual(self.data["project"]["kind"], "game")
        self.assertIn("# Preset: godot", (self.target / "ravdo.toml").read_text())
        self.assertNotIn("no preset for stack", self.done.stderr)
        self.assertEqual(set(self.data["board"]["roadmap_categories"]), CATEGORIES)
        self.assertEqual(self.data["gates"]["debt_label"], "playtest-debt")
        for name in ("format", "lint", "test", "shot", "smoke", "run"):
            self.assertTrue(self.data["commands"][name], name)

    def test_a_vendored_gdunit4_does_not_fail_the_privacy_scan(self):
        self.assertEqual(self.data["privacy"]["skip_prefixes"], ["addons/gdUnit4/"])
        scan = self.box.ravdo(self.target, "scan")
        self.assertEqual(scan.returncode, 0, scan.stdout + scan.stderr)

    def test_rules_reach_agents_md(self):
        agents = (self.target / "AGENTS.md").read_text()
        for text in ("deterministic", "content as data", "playtest-debt"):
            self.assertIn(text, agents.lower())

    def test_check_runs_gdunit_headless_and_gdlint(self):
        check = self.box.ravdo(self.target, "check", "--jobs", "2")
        self.assertEqual(check.returncode, 0, check.stdout + check.stderr)
        self.assertIn("All checks passed.", check.stdout)
        calls = self.calls()
        tests = [c for c in calls if c.startswith("godot") and "GdUnitCmdTool.gd" in c]
        self.assertEqual(len(tests), 1, calls)
        self.assertIn("--headless", tests[0])
        lint = [c for c in calls if c.startswith("gdlint")]
        self.assertEqual(len(lint), 1, calls)
        self.assertIn("scripts/main.gd", lint[0])
        self.assertNotIn("addons", lint[0])
        self.assertNotIn(".ravdo", lint[0])

    def test_init_without_gitignore_keeps_import_cache_out_of_git_status(self):
        self.assertFalse((support.REPO / "tests/fixtures/presets/godot/.gitignore").exists())
        self.fake(
            "godot",
            FAKE + 'case "$*" in *--import*)\n'
            "mkdir -p .godot/imported\n"
            "echo cache > .godot/imported/asset.cache\n"
            "echo metadata > .godot/global_script_class_cache.cfg\n"
            ";; esac\n",
        )
        check = self.box.ravdo(self.target, "check", "--jobs", "2")
        self.assertEqual(check.returncode, 0, check.stdout + check.stderr)
        self.assertTrue((self.target / ".godot/imported/asset.cache").is_file())
        status = self.box.git(self.target, "status", "--porcelain", "--untracked-files=all")
        self.assertNotIn(".godot/", status)
        self.assertNotIn(".godot/", self.box.git(self.target, "ls-files"))

    def test_refresh_restores_cache_ignore_and_preserves_project_rules(self):
        path = self.target / ".gitignore"
        path.write_text("local-cache/\n" + path.read_text().replace("/.godot/\n", ""))
        cfg = config.load(self.target)
        self.assertIn(".gitignore", init.apply_blocks(self.target, cfg))
        self.assertTrue(path.read_text().startswith("local-cache/\n"))
        self.assertEqual(path.read_text().count("/.godot/\n"), 1)
        self.assertNotIn(".gitignore", init.apply_blocks(self.target, cfg))

    def test_format_shot_and_smoke_use_the_wrapper(self):
        for command in ("format", "shot", "smoke"):
            done = self.box.ravdo(self.target, command)
            self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        calls = "\n".join(self.calls())
        self.assertIn("gdformat", calls)
        self.assertIn("scripts/main.gd", calls)
        self.assertNotIn("addons", calls)
        shot = next(c for c in self.calls() if "--write-movie" in c)
        self.assertIn("reports/", shot)
        self.assertNotIn("--headless", shot)
        self.assertTrue(any("--quit-after" in c and "--headless" in c for c in self.calls()))

    def test_godot_variable_picks_the_binary(self):
        other = self.box.base / "fakebin" / "godot4"
        other.write_text(FAKE)
        other.chmod(stat.S_IRWXU)
        self.box.env["GODOT"] = "godot4"
        done = self.run_configured(self.target, "smoke")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertTrue(any(c.startswith("godot4 ") for c in self.calls()), self.calls())

    def test_failing_tests_fail_the_command(self):
        failing = self.box.base / "fakebin" / "godot"
        failing.write_text("#!/bin/sh\nexit 100\n")
        done = self.box.ravdo(self.target, "test")
        self.assertEqual(done.returncode, 100, done.stdout + done.stderr)

    def test_gdunit_warnings_exit_101_passes_and_says_so(self):
        warning = self.box.base / "fakebin" / "godot"
        warning.write_text('#!/bin/sh\ncase "$*" in *GdUnitCmdTool*) exit 101 ;; esac\n')
        done = self.run_configured(self.target, "test")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertIn("exit 101", done.stderr)

    def test_smoke_fails_when_godot_prints_a_script_error(self):
        # Godot exits 0 after a parse error; only its output says so (RV-295).
        noisy = self.box.base / "fakebin" / "godot"
        noisy.write_text(
            '#!/bin/sh\ncase "$*" in *--import*) exit 0 ;; esac\n'
            'echo "SCRIPT ERROR: Parse Error: Expected closing \\")\\"."\n'
            'echo "          at: GDScript::reload (res://main.gd:3)"\n'
        )
        done = self.run_configured(self.target, "smoke")
        self.assertNotEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertIn("SCRIPT ERROR", done.stdout + done.stderr)
        self.assertIn("script error", done.stderr)

    def smoke_printing(self, *lines):
        """Run smoke with a godot that prints these lines and exits 0."""
        echoes = "".join(f'echo "{line}"\n' for line in lines)
        self.fake("godot", '#!/bin/sh\ncase "$*" in *--import*) exit 0 ;; esac\n' + echoes)
        return self.run_configured(self.target, "smoke")

    def test_smoke_fails_when_a_scene_or_script_fails_to_load(self):
        # Godot 4.7.2 exits 0 and prints no SCRIPT ERROR for these (RV-314).
        for line in (
            "ERROR: Failed loading resource: res://gone.gd.",
            "ERROR: Failed loading resource: res://child.tscn.",
            "ERROR: Failed loading resource: res://level.scn.",
            'ERROR: Failed to load script res://main.gd with error "Parse error".',
        ):
            done = self.smoke_printing(line, "   at: _load (core/io/resource_loader.cpp:317)")
            self.assertEqual(done.returncode, 1, line + done.stdout + done.stderr)
            self.assertIn("failed to load", done.stderr)

    def test_smoke_ignores_other_engine_errors(self):
        done = self.smoke_printing(
            "ERROR: Failed loading resource: res://icon.png.",
            "ERROR: Something else went wrong.",
        )
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)

    def test_smoke_keeps_a_failing_godot_exit_code(self):
        failing = self.box.base / "fakebin" / "godot"
        failing.write_text('#!/bin/sh\ncase "$*" in *--import*) exit 0 ;; esac\nexit 7\n')
        done = self.run_configured(self.target, "smoke")
        self.assertEqual(done.returncode, 7, done.stdout + done.stderr)

    def test_every_godot_command_imports_first_even_with_a_cache(self):
        (self.target / ".godot").mkdir()  # stale: a class_name script added since is not in it
        for command in ("test", "smoke", "shot", "run"):
            self.log.unlink(missing_ok=True)
            done = self.run_configured(self.target, command)
            self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
            calls = self.calls()
            self.assertEqual(len(calls), 2, (command, calls))
            self.assertIn("--import", calls[0], command)
            self.assertNotIn("--import", calls[1], command)

    def test_import_skips_the_reports_folder(self):
        done = self.run_configured(self.target, "test")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertTrue((self.target / "reports" / ".gdignore").is_file())

    # RV-291: gdtoolkit lookup, the missing addon and `godot-tool setup`.

    def tool(self, *args, without=(), **env):
        """Run the installed godot-tool with only the fakes and the basics it needs on PATH, so
        this machine's own uvx, gdtoolkit and curl stay out of reach."""
        basics = self.box.base / "basics"
        if not basics.exists():
            basics.mkdir()
            for name in ("basename", "find", "gzip", "mkdir", "mktemp", "mv", "rm", "tar", "tr"):
                (basics / name).symlink_to(shutil.which(name))
            (basics / "xargs").symlink_to(shutil.which("xargs"))
        for name in without:
            (self.box.base / "fakebin" / name).unlink()
        return subprocess.run(
            [shutil.which("sh"), ".ravdo/presets/godot/godot-tool", *args],
            cwd=self.target,
            env={**self.box.env, "PATH": f"{self.box.base / 'fakebin'}:{basics}", **env},
            capture_output=True,
            text=True,
        )

    def fake(self, name, body=FAKE):
        path = self.box.base / "fakebin" / name
        path.write_text(body)
        path.chmod(stat.S_IRWXU)

    def test_gdtoolkit_comes_from_path_before_uvx(self):
        self.fake("uvx")
        for command in ("lint", "format"):
            done = self.tool(command)
            self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual([c.split()[0] for c in self.calls()], ["gdlint", "gdformat"])

    def test_without_gdtoolkit_on_path_uvx_runs_the_pinned_spec(self):
        self.fake("uvx")
        self.assertEqual(self.tool("lint", without=("gdlint", "gdformat")).returncode, 0)
        self.assertEqual(self.tool("format", GDTOOLKIT_SPEC="gdtoolkit==4.3.4").returncode, 0)
        lint, fmt = self.calls()
        self.assertIn("uvx --from gdtoolkit==4.5.0 gdlint ", lint)
        self.assertIn("scripts/main.gd", lint)
        self.assertNotIn("addons", lint)
        self.assertIn("uvx --from gdtoolkit==4.3.4 gdformat ", fmt)

    def versioned_tool(self, name, version, status=0):
        self.fake(
            name,
            '#!/bin/sh\nif [ "${1:-}" = --version ]; then\n'
            f"echo '{version}'\nexit {status}\nfi\n" + FAKE.split("\n", 1)[1],
        )

    def test_gdtoolkit_3_on_path_uses_uvx_for_execution_and_resolution(self):
        self.fake("uvx")
        for command, name in (
            ("lint", "gdlint"),
            ("format", "gdformat"),
            ("format-check", "gdformat"),
        ):
            with self.subTest(command=command):
                self.versioned_tool(name, f"{name} 3.5.0")
                resolved = self.tool("resolve", command)
                args = ["uvx", "--from", "gdtoolkit==4.5.0", name]
                if command == "format-check":
                    args.append("--check")
                self.assertEqual(resolved.returncode, 0, resolved.stderr)
                self.assertEqual(resolved.stdout.splitlines(), args)
                done = self.tool(command)
                self.assertEqual(done.returncode, 0, done.stderr)
                self.assertTrue(self.calls()[-1].startswith(" ".join(args) + " "), self.calls())

    def test_gdtoolkit_3_without_uvx_fails_in_one_line_naming_the_version(self):
        for command, name in (
            ("lint", "gdlint"),
            ("format", "gdformat"),
            ("format-check", "gdformat"),
        ):
            self.versioned_tool(name, f"{name} 3.5.0")
            for prefix in ((), ("resolve",)):
                done = self.tool(*prefix, command)
                self.assertNotEqual(done.returncode, 0)
                self.assertEqual(len(done.stderr.splitlines()), 1, done.stderr)
                self.assertIn(f"{name} 3.5.0", done.stderr)
                self.assertIn('uv tool install "gdtoolkit==4.5.0"', done.stderr)
        self.assertEqual(self.calls(), [])

    def test_gdtoolkit_4_or_unreadable_version_keeps_path_priority(self):
        self.fake("uvx")
        for name, command in (("gdlint", "lint"), ("gdformat", "format")):
            for version, status in (
                (f"{name} 4.5.0", 0),
                ("", 0),
                ("unknown", 0),
                (f"{name} 3.5.0", 1),
            ):
                with self.subTest(name=name, version=version, status=status):
                    self.versioned_tool(name, version, status)
                    self.assertEqual(self.tool("resolve", command).stdout.splitlines(), [name])
                    done = self.tool(command)
                    self.assertEqual(done.returncode, 0, done.stderr)
                    self.assertTrue(self.calls()[-1].startswith(name + " "), self.calls())

    def test_without_gdtoolkit_and_uvx_one_line_names_the_install_command(self):
        for command, name in (("lint", "gdlint"), ("format", "gdformat")):
            done = self.tool(command, without=(name,))
            self.assertNotEqual(done.returncode, 0)
            self.assertEqual(len(done.stderr.splitlines()), 1, done.stderr)
            self.assertIn(name, done.stderr)
            self.assertIn('uv tool install "gdtoolkit==4.5.0"', done.stderr)

    def test_test_without_the_addon_fails_in_one_line_before_godot(self):
        shutil.rmtree(self.target / "addons")
        done = self.tool("test")
        self.assertNotEqual(done.returncode, 0)
        self.assertEqual(len(done.stderr.splitlines()), 1, done.stderr)
        self.assertIn("addons/gdUnit4", done.stderr)
        self.assertIn("godot-tool setup", done.stderr)
        self.assertEqual(self.calls(), [])

    def test_doctor_reports_the_missing_addon_in_the_same_words(self):
        present = self.box.ravdo(self.target, "doctor", "--offline")
        self.assertNotIn("GdUnit4", present.stdout)
        shutil.rmtree(self.target / "addons")
        message = self.tool("test").stderr.strip().removeprefix("godot-tool: ")
        doctor = self.box.ravdo(self.target, "doctor", "--offline")
        self.assertEqual(doctor.returncode, 1, doctor.stdout)  # `test` fails without it (RV-386)
        self.assertIn(f"MISSING {message}\n", doctor.stdout)

    def release(self, top="gdUnit4-abc123"):
        """A stand-in release archive, and a curl that "downloads" it."""
        source = self.box.base / "release" / top / "addons" / "gdUnit4"
        (source / "bin").mkdir(parents=True)
        (source / "bin" / "GdUnitCmdTool.gd").write_text("extends SceneTree\n")
        archive = self.box.base / "release.tar.gz"
        with tarfile.open(archive, "w:gz") as tar:
            tar.add(source.parents[1], arcname=top)
        self.fake(
            "curl",
            FAKE + 'while [ "$1" != -o ]; do shift; done\n'
            f'"{sys.executable}" -I -c "import shutil,sys; shutil.copy(*sys.argv[1:])" '
            f'"{archive}" "$2"\n',
        )

    def leftovers(self):
        return [p.name for p in (self.target / "addons").iterdir() if p.name != "gdUnit4"]

    def test_setup_downloads_the_pinned_release_into_addons(self):
        shutil.rmtree(self.target / "addons")
        self.release()
        done = self.tool("setup")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertTrue((self.target / "addons/gdUnit4/bin/GdUnitCmdTool.gd").is_file())
        self.assertEqual(self.leftovers(), [])
        for part in ("credit GdUnit4", "Mike Schulze", "MIT", "github.com/MikeSchulze/gdUnit4"):
            self.assertIn(part, done.stdout)
        self.assertIn("CREDITS.md", done.stdout)
        (curl,) = self.calls()
        self.assertIn("gdUnit4/archive/", curl)
        self.assertEqual(self.tool("test").returncode, 0)

    def test_setup_never_overwrites_an_existing_addon(self):
        self.release()
        before = sorted((self.target / "addons").rglob("*"))
        done = self.tool("setup")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("already", done.stderr)
        self.assertEqual(sorted((self.target / "addons").rglob("*")), before)
        self.assertEqual(self.calls(), [])

    def test_a_failed_download_fails_setup_and_leaves_nothing(self):
        shutil.rmtree(self.target / "addons")
        self.fake("curl", "#!/bin/sh\nexit 22\n")
        done = self.tool("setup")
        self.assertNotEqual(done.returncode, 0)
        self.assertIn("could not download", done.stderr)
        self.assertEqual(list((self.target / "addons").iterdir()), [])

    def test_only_setup_downloads(self):
        shutil.rmtree(self.target / "addons")
        self.release()
        for command in ("test", "lint", "format", "smoke", "run"):
            self.tool(command)
        self.box.ravdo(self.target, "doctor", "--offline")
        self.assertFalse((self.target / "addons").exists())
        self.assertNotIn("curl", "\n".join(self.calls()))

    @unittest.skipUnless(os.environ.get("RAVDO_NETWORK"), "downloads GdUnit4: set RAVDO_NETWORK=1")
    def test_setup_downloads_the_real_release(self):
        shutil.rmtree(self.target / "addons")
        done = self.box.ravdo(self.target, "doctor", "--offline")
        self.assertIn("GdUnit4 is missing", done.stdout)
        done = subprocess.run(
            ["sh", ".ravdo/presets/godot/godot-tool", "setup"],
            cwd=self.target,
            env=self.box.env,
            capture_output=True,
            text=True,
        )
        self.assertEqual(done.returncode, 0, done.stderr)
        addon = self.target / "addons" / "gdUnit4"
        self.assertTrue((addon / "bin" / "GdUnitCmdTool.gd").is_file())
        self.assertIn('version="6.2.3"', (addon / "plugin.cfg").read_text())
        self.assertEqual(self.leftovers(), [])
