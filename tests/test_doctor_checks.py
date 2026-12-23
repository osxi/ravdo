"""Doctor findings with fixtures: managed files, config keys, newer tag, backend (INS-004)."""

import contextlib
import io
import os
import subprocess
import unittest
from pathlib import Path
from unittest.mock import patch

import support
from ravdo import config, dispatch, doctor, doctor_checks, lock, presets, tomlwrite

FIXTURES = Path(__file__).resolve().parent / "fixtures"
REFERENCE = FIXTURES / "ravdo-board-reference"
GITCONFIG = "[user]\n\tname = ravdo test\n\temail = test@example.com\n"


def installed(toml: str = "", source: str = lock.LOCAL, version: str = "0.1.0") -> Path:
    """A project root with .ravdo/ files and a lock that matches them."""
    root = support.mkdtemp(prefix="ravdo-doctor-")
    (root / "ravdo.toml").write_text('[project]\nname = "demo"\n' + toml, encoding="utf-8")
    (root / ".ravdo" / "docs").mkdir(parents=True)
    (root / ".ravdo" / "VERSION").write_text(version + "\n", encoding="utf-8")
    (root / ".ravdo" / "docs" / "guide.md").write_text("guide\n", encoding="utf-8")
    lock.write(root, version, source, "")
    return root


def run_doctor(root: Path, tools=None, args=(), npx_problem=lambda *_: "") -> tuple[int, str]:
    """Doctor on `root`; `tools` maps a tool name to its path (default: everything is found).
    The found npx is a fake name, so it is not run unless `npx_problem` is None."""
    cfg = config.load(root)

    def which(name, *args, **kwargs):
        return "tool" if tools is None else tools.get(name)

    buf = io.StringIO()
    with (
        contextlib.redirect_stdout(buf),
        patch.object(doctor.shutil, "which", side_effect=which),
        patch.object(doctor.presets, "names", return_value=["generic"]),
        patch.object(doctor, "npx_problem", npx_problem or doctor.npx_problem),
    ):
        rc = dispatch.dispatch("doctor", list(args), cfg)
    return rc, buf.getvalue()


class ManagedFilesTest(unittest.TestCase):
    def test_an_untouched_install_is_clean(self):
        rc, out = run_doctor(installed())
        self.assertEqual(rc, 0, out)
        self.assertIn("ok      managed files match .ravdo/lock.json (2 files)", out)

    def test_a_modified_managed_file_is_a_problem(self):
        root = installed()
        (root / ".ravdo" / "docs" / "guide.md").write_text("edited\n", encoding="utf-8")
        rc, out = run_doctor(root)
        self.assertEqual(rc, 1, out)
        self.assertIn("MISSING managed file modified: .ravdo/docs/guide.md", out)
        self.assertIn(".ravdo-plugins", out)

    def test_added_and_removed_managed_files_are_reported(self):
        root = installed()
        (root / ".ravdo" / "docs" / "guide.md").unlink()
        (root / ".ravdo" / "extra.txt").write_text("x\n", encoding="utf-8")
        rc, out = run_doctor(root)
        self.assertEqual(rc, 1, out)
        self.assertIn("managed file removed: .ravdo/docs/guide.md", out)
        self.assertIn("managed file added: .ravdo/extra.txt", out)

    def test_python_caches_are_not_drift(self):
        root = installed()
        cache = root / ".ravdo" / "lib" / "__pycache__"
        cache.mkdir(parents=True)
        (cache / "x.cpython-311.pyc").write_bytes(b"\0")
        rc, out = run_doctor(root)
        self.assertEqual(rc, 0, out)

    def test_a_missing_lock_is_information_not_a_failure(self):
        root = installed()
        (root / lock.PATH).unlink()
        rc, out = run_doctor(root)
        self.assertEqual(rc, 0, out)
        self.assertIn("info    no .ravdo/lock.json", out)

    def test_an_unreadable_lock_is_a_problem(self):
        root = installed()
        (root / lock.PATH).write_text("{not json", encoding="utf-8")
        rc, out = run_doctor(root)
        self.assertEqual(rc, 1, out)
        self.assertIn("MISSING cannot read .ravdo/lock.json", out)

    def test_a_self_hosted_repo_has_no_lock_to_check(self):
        root = installed('[ravdo]\nmode = "self"\n')
        (root / ".ravdo" / "docs" / "guide.md").write_text("edited\n", encoding="utf-8")
        rc, out = run_doctor(root)
        self.assertEqual(rc, 0, out)
        self.assertNotIn("managed file modified", out)
        self.assertNotIn("lock.json", out)


class ConfigKeysTest(unittest.TestCase):
    def test_an_unknown_key_is_a_problem_with_a_suggestion(self):
        rc, out = run_doctor(installed("[polcy]\nmax_workers = 2\n[policy]\nmax_wrkers = 2\n"))
        self.assertEqual(rc, 1, out)
        self.assertIn("MISSING ravdo.toml: unknown key [polcy] (did you mean [policy]?)", out)
        self.assertIn("ravdo.toml: unknown key policy.max_wrkers (did you mean max_workers?)", out)

    def test_every_known_and_free_form_key_is_accepted(self):
        toml = """
[commands]
setup = "make setup"
lint = "ruff check"
[commands.override]
anything = "tools/x"
[check]
changelog_guard = false
[check.extra]
leak = "python3 leak.py"
[board.roadmap_categories]
ZZ = "mine"
[worker]
launcher = "herdr"
monitor = "herdr"
notifier = "stdout"
[worker.approvals]
whatever = "yes"
[release]
adapter = "local"
[telemetry]
store = "jsonl"
branch_regex = "x"
merge_subject = "y"
done_subject = "z"
fix_subject = "w"
[telemetry.subsystems]
core = ["a/"]
[models.tiers]
cheap = "haiku"
[hotspots.files]
"a.py" = 10
"""
        rc, out = run_doctor(installed(toml))
        self.assertNotIn("unknown key", out)
        self.assertIn("ok      ravdo.toml keys are all known", out)

    def test_bundled_presets_write_only_known_keys(self):
        for name in ("generic", "go", "rust"):
            with self.subTest(preset=name):
                root = installed()
                body = tomlwrite.dumps(presets.load(name).config)
                (root / "ravdo.toml").write_text(
                    '[project]\nname = "demo"\n' + body, encoding="utf-8"
                )
                _, out = run_doctor(root)
                self.assertNotIn("unknown key", out)

    def test_a_missing_command_is_reported(self):
        root = installed('[commands]\ntest = "synthetic-missing-tool --all"\n')
        rc, out = run_doctor(root, tools={"git": "git"})
        self.assertIn("missing commands.test: synthetic-missing-tool", out)
        self.assertEqual(rc, 0, "an absent project command does not fail doctor")


class ToolsTest(unittest.TestCase):
    def test_assignment_prefix_limits(self):
        for command, expected in (
            ("", None),
            ("UV_CACHE_DIR=.uv-cache", None),
            ('UV_CACHE_DIR="cache directory" TOOL_MODE=check', None),
            ('UV_CACHE_DIR="unterminated', 'UV_CACHE_DIR="unterminated'),
            ("./tool=value argument", "./tool=value"),
            ("1INVALID=value uvx", "1INVALID=value"),
            ("env", "env"),
            ("env UV_CACHE_DIR=.uv-cache", "env"),
            ("env -i UV_CACHE_DIR=.uv-cache uvx", "env"),
            ('env UV_CACHE_DIR="unterminated', "env"),
        ):
            with self.subTest(command=command):
                self.assertEqual(doctor_checks.command_tool(command), expected)

    def test_assignment_prefixes_probe_the_wrapped_tool(self):
        for table in ("commands", "check.extra"):
            for command in (
                "env UV_CACHE_DIR=.uv-cache uvx ruff@0.14.3 check .",
                'env UV_CACHE_DIR="cache directory" TOOL_MODE=check uvx ruff@0.14.3 check .',
                "UV_CACHE_DIR=.uv-cache uvx ruff@0.14.3 check .",
                'UV_CACHE_DIR="cache directory" TOOL_MODE=check uvx ruff@0.14.3 check .',
            ):
                for present in (False, True):
                    with self.subTest(table=table, command=command, present=present):
                        root = installed(f"[{table}]\nlint = {command!r}\n")
                        tools = {"git": "git", "env": "env"}
                        if present:
                            tools["uvx"] = "uvx"
                        rc, out = run_doctor(root, tools=tools)
                        self.assertEqual(rc, 0, out)
                        status = "ok      " if present else "missing "
                        self.assertIn(f"{status}{table}.lint: uvx", out)
                        self.assertNotIn(f"{table}.lint: env", out)

    def test_extra_tools_are_checked_without_running_them_or_failing(self):
        root = installed(
            '[check.extra]\nmissing = "synthetic-missing-tool --all"\n'
            'present = "python3 synthetic.py"\nempty = ""\n'
        )
        rc, out = run_doctor(root, tools={"git": "git", "python3": "python3"})
        self.assertEqual(rc, 0, out)
        self.assertIn("missing check.extra.missing: synthetic-missing-tool", out)
        self.assertIn("ok      check.extra.present: python3", out)
        self.assertNotIn("check.extra.empty:", out)

    def test_agent_tools_and_the_pinned_backlog_are_information(self):
        tools = {"git": "git", "claude": "claude", "npx": "npx"}
        rc, out = run_doctor(installed(), tools=tools)
        self.assertEqual(rc, 0, out)
        self.assertIn("info    claude: found", out)
        self.assertIn("info    codex: not found", out)
        self.assertIn("info    herdr: not found", out)
        picked = "worker launcher: headless (bundled), picked: Herdr is not installed"
        self.assertIn(picked, out)
        self.assertIn("worker monitor: headless (bundled)", out)
        rc, out = run_doctor(installed('[worker]\nlauncher = "herdr"\n'), tools=tools)
        self.assertEqual(rc, 0, out)
        self.assertIn("missing herdr, which [worker] launcher names", out)
        self.assertIn("info    backlog.md 1.53.0 (pinned; npx fetches it on first use)", out)


class NpxProbeTest(unittest.TestCase):
    """An asdf or mise shim is on PATH even when no Node.js version is set, and then fails."""

    def doctor_with_npx(self, body: str) -> tuple[int, str]:
        npx = support.mkdtemp(prefix="ravdo-npx-") / "npx"
        npx.write_text("#!/bin/sh\n" + body, encoding="utf-8")
        npx.chmod(0o755)
        return run_doctor(installed(), tools={"git": "git", "npx": str(npx)}, npx_problem=None)

    def test_an_npx_that_does_not_run_is_reported_with_its_reason(self):
        rc, out = self.doctor_with_npx("echo 'No version is set for command npx' >&2\nexit 126\n")
        self.assertEqual(rc, 0, out)  # like an npx that is not there: only the board CLI needs it
        self.assertIn("missing npx is on PATH but does not run: No version is set", out)
        self.assertIn("set a Node.js version", out)
        self.assertNotIn("ok      npx", out)

    def test_an_npx_that_runs_in_the_project_folder_is_ok(self):
        rc, out = self.doctor_with_npx("test -f ravdo.toml && echo 10.0.0\n")
        self.assertEqual(rc, 0, out)
        self.assertIn("ok      npx (Node.js", out)

    def test_the_probe_tells_node_to_leave_no_compile_cache_behind(self):
        rc, out = self.doctor_with_npx('test "$NODE_DISABLE_COMPILE_CACHE" = 1\n')
        self.assertEqual(rc, 0, out)
        self.assertIn("ok      npx (Node.js", out)

    def test_a_missing_npx_stays_optional(self):
        rc, out = run_doctor(installed(), tools={"git": "git"})
        self.assertEqual(rc, 0, out)
        self.assertIn("missing npx (Node.js", out)


def tagged_repo(*tags: str) -> str:
    """A git repo with the given tags; returns its file:// url."""
    base = support.mkdtemp(prefix="ravdo-tags-")
    (base / "gitconfig").write_text(GITCONFIG, encoding="utf-8")
    env = {**os.environ, "GIT_CONFIG_GLOBAL": str(base / "gitconfig"), "GIT_CONFIG_NOSYSTEM": "1"}
    repo = base / "repo"
    repo.mkdir()

    def git(*args):
        subprocess.run(["git", *args], cwd=repo, env=env, check=True, capture_output=True)

    git("init", "-q")
    git("commit", "-q", "--allow-empty", "-m", "start")
    for tag in tags:
        git("tag", tag)
    return repo.as_uri()


class NewerTagTest(unittest.TestCase):
    def test_offline_skips_the_network_and_only_removes_the_release_line(self):
        root = installed(source="https://example.invalid/ravdo.git")
        self.sandbox = lambda: None  # its bubblewrap run is local, not the network
        with (
            patch("ravdo.doctor_checks.newest_release", return_value="0.2.0") as newest,
            patch("ravdo.worker_sandbox.unavailable", self.sandbox),
        ):
            rc, online = run_doctor(root)
            self.assertEqual(rc, 0, online)
            newest.assert_called_once_with("https://example.invalid/ravdo.git")
        with (
            patch("ravdo.doctor_checks.subprocess.run") as network,
            patch("ravdo.worker_sandbox.unavailable", self.sandbox),
        ):
            rc, offline = run_doctor(root, args=["--offline"])
            self.assertEqual(network.call_count, 0, "offline must not launch a network probe")
        self.assertEqual(rc, 0, offline)
        self.assertEqual(
            offline,
            "".join(
                line for line in online.splitlines(keepends=True) if "newer release" not in line
            ),
        )

    def test_a_newer_tag_is_reported_and_never_fails(self):
        root = installed(source=tagged_repo("v0.1.0", "v0.2.0", "v0.10.0", "nightly"))
        rc, out = run_doctor(root)
        self.assertEqual(rc, 0, out)
        self.assertIn("info    newer release v0.10.0 available (installed v0.1.0)", out)
        self.assertIn(".ravdo/ravdo upgrade --check", out)

    def test_up_to_date_is_information(self):
        root = installed(source=tagged_repo("v0.1.0"))
        rc, out = run_doctor(root)
        self.assertEqual(rc, 0, out)
        self.assertIn("info    ravdo v0.1.0 is the newest release", out)

    def test_an_unreachable_source_never_fails(self):
        root = installed(source=(support.mkdtemp() / "gone").as_uri())
        rc, out = run_doctor(root)
        self.assertEqual(rc, 0, out)
        self.assertIn("info    could not check for a newer release", out)

    def test_a_local_install_is_not_checked(self):
        rc, out = run_doctor(installed(source=lock.LOCAL))
        self.assertEqual(rc, 0, out)
        self.assertIn("info    newer release check skipped: installed from a local checkout", out)

    def test_the_remote_never_prompts_or_hangs(self):
        seen = {}

        def fake_run(cmd, **kwargs):
            seen.update(kwargs)
            return subprocess.CompletedProcess(cmd, 0, "", "")

        root = installed(source="https://example.invalid/ravdo.git")
        with patch("ravdo.doctor_checks.subprocess.run", side_effect=fake_run):
            rc, out = run_doctor(root)
        self.assertEqual(rc, 0, out)
        self.assertEqual(seen["env"]["GIT_TERMINAL_PROMPT"], "0")
        self.assertIn("BatchMode=yes", seen["env"]["GIT_SSH_COMMAND"])
        self.assertGreater(seen["timeout"], 0)

    def test_a_timeout_never_fails(self):
        root = installed(source="https://example.invalid/ravdo.git")
        boom = subprocess.TimeoutExpired("git", 1)
        with patch("ravdo.doctor_checks.subprocess.run", side_effect=boom):
            rc, out = run_doctor(root)
        self.assertEqual(rc, 0, out)
        self.assertIn("info    could not check for a newer release", out)


class BoardBackendTest(unittest.TestCase):
    def project(self, script: str | None = None) -> Path:
        root = installed('[board]\nbackend = "synth"\n')
        plugins = root / ".ravdo-plugins"
        plugins.mkdir()
        target = plugins / "ravdo-board-synth"
        if script is None:
            target.symlink_to(REFERENCE)
        else:
            target.write_text(script, encoding="utf-8")
            target.chmod(0o755)
        return root

    def test_the_bundled_backend_is_not_called(self):
        rc, out = run_doctor(installed())
        self.assertEqual(rc, 0, out)
        self.assertIn("ok      board backend backlog-md (bundled)", out)
        self.assertNotIn("board capabilities", out)

    def test_a_working_backend_is_listed_and_passes(self):
        rc, out = run_doctor(self.project())
        self.assertEqual(rc, 0, out)
        self.assertIn("ok      board backend synth", out)
        self.assertIn("ok      board capabilities: reference", out)

    def test_a_backend_that_fails_its_capabilities_call_is_a_problem(self):
        root = self.project('#!/bin/sh\necho \'{"error": "synthetic failure"}\'\nexit 1\n')
        rc, out = run_doctor(root)
        self.assertEqual(rc, 1, out)
        self.assertIn("MISSING board capabilities:", out)
        self.assertIn("synthetic failure", out)

    def test_a_backend_missing_required_verbs_is_a_problem(self):
        body = '#!/bin/sh\necho \'{"protocol": 1, "name": "thin", "verbs": ["list"]}\'\n'
        rc, out = run_doctor(self.project(body))
        self.assertEqual(rc, 1, out)
        self.assertIn("MISSING board capabilities:", out)
        self.assertIn("required verbs missing", out)

    def test_an_unresolvable_backend_is_reported_once(self):
        root = installed('[board]\nbackend = "nope"\n')
        rc, out = run_doctor(root, tools={"git": "git", "npx": "npx"})
        self.assertEqual(rc, 1, out)
        self.assertEqual(out.count("ravdo-board-nope"), 1, out)
        self.assertNotIn("board capabilities", out)


class OverridesAndPluginsTest(unittest.TestCase):
    def test_overrides_and_plugins_are_listed(self):
        root = installed('[commands.override]\nscan = "tools/scan.sh"\n')
        (root / "tools").mkdir()
        scan = root / "tools" / "scan.sh"
        scan.write_text("#!/bin/sh\n", encoding="utf-8")
        scan.chmod(0o755)
        plugin = root / ".ravdo-plugins" / "ravdo-hello"
        plugin.parent.mkdir()
        plugin.write_text("#!/bin/sh\n", encoding="utf-8")
        plugin.chmod(0o755)
        rc, out = run_doctor(root)
        self.assertEqual(rc, 0, out)
        self.assertIn("ok      plugins: ravdo-hello (.ravdo-plugins)", out)
        self.assertIn("ok      override scan -> tools/scan.sh", out)

    def test_a_missing_override_is_a_problem(self):
        rc, out = run_doctor(installed('[commands.override]\nscan = "tools/gone.sh"\n'))
        self.assertEqual(rc, 1, out)
        self.assertIn("MISSING override scan -> tools/gone.sh", out)


if __name__ == "__main__":
    unittest.main()
