"""`ravdo worker launch` runs a Claude worker in the OS sandbox (RV-343).

The launcher is the fake Herdr of test_worker with real worktrees; no Claude Code runs. The
preflight is stubbed, except in the last classes, which run the system's own sandbox. What launch
writes on each platform is tested on every platform, by naming it.
"""

import contextlib
import io
import json
import os
import shutil
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import patch

import support  # noqa: F401
import test_worker as base
from ravdo import (
    config,
    doctor_checks,
    launcher,
    launcher_herdr,
    worker_launch,
    worker_sandbox,
    worker_state,
)

git = base.git
BRANCH = "feat/rv-8-worker-cmd"


def out_of(cwd, *args):
    code, text = worker_state.git(cwd, *args)
    assert not code, text
    return text


class SandboxBase(base.WorkerTestBase):
    toml = ""

    def setUp(self):
        super().setUp()
        self.sandbox_ready(None)
        git(self.root, "config", "user.name", "t")
        git(self.root, "config", "user.email", "t@example.invalid")  # privacy-ok
        (self.root / ".gitignore").write_text("reports/\n*.local.*\n")
        (self.root / "ravdo.toml").write_text(base.TOML + self.toml)
        git(self.root, "add", "-A")
        git(self.root, "commit", "-qm", "base")
        self.cfg = config.load(self.root)
        self.home = self.tmp / "home"
        (self.home / ".ssh").mkdir(parents=True)
        for name in (".netrc", ".claude.json"):
            (self.home / name).write_text("synthetic\n")
        (self.home / ".claude" / "backups").mkdir(parents=True)
        for name, age in ((".claude.json.tmp.1.old", 7200), (".claude.json.tmp.2.new", 0)):
            (self.home / name).write_text("synthetic\n")
            os.utime(self.home / name, (time.time() - age,) * 2)
        env = {"HOME": str(self.home), "RAVDO_CPU_DIR": str(self.tmp / "cpu"), "GH_TOKEN": "x"}
        env |= {"SYNTHETIC_API_KEY": "x", "ANTHROPIC_API_KEY": "x"}
        patcher = patch.dict(os.environ, env)
        patcher.start()
        self.addCleanup(patcher.stop)
        real = launcher_herdr.herdr_json

        def create(*args):
            if args[:2] == ("worktree", "create"):
                branch = args[args.index("--branch") + 1]
                git(self.root, "worktree", "add", "-qb", branch, str(self.wt), "main")
            return real(*args)

        patcher = patch.object(launcher_herdr, "herdr_json", side_effect=create)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.addCleanup(self.drop_tmp)

    def drop_tmp(self):
        for record in worker_state.records(self.root):
            worker_state.forget(self.root, record)

    def launch(self, kind="claude", model="sonnet"):
        return self.run_worker("launch", "8", "worker-cmd", kind, model, "high", "none", "")

    def start(self):
        return next((c for c in self.calls() if c[:2] == ["agent", "start"]), None)

    def settings(self):
        path = worker_state.folder(self.root, BRANCH) / worker_state.SETTINGS
        return json.loads(path.read_text())


class SandboxLaunchTest(SandboxBase):
    def test_launch_detaches_records_and_starts_with_the_outside_settings(self):
        rc, out, err = self.launch()
        self.assertEqual(rc, 0, err)
        self.assertEqual(out_of(self.wt, "rev-parse", "--abbrev-ref", "HEAD"), "HEAD")
        record = worker_state.for_worktree(self.root, self.wt)
        tip = out_of(self.root, "rev-parse", BRANCH)
        self.assertEqual((record["branch"], record["tip"]), (BRANCH, tip))
        settings = worker_state.folder(self.root, BRANCH) / worker_state.SETTINGS
        self.assertFalse(settings.is_relative_to(self.wt))
        self.assertTrue(worker_sandbox.started_with(self.start(), settings))
        self.assertNotIn("Unsandboxed", err)

    def test_the_settings_enforce_the_sandbox(self):
        self.assertEqual(self.launch()[0], 0)
        got = self.settings()
        box = got["sandbox"]
        self.assertIs(box["enabled"], True)
        self.assertIs(box["failIfUnavailable"], True)
        self.assertIs(box["allowUnsandboxedCommands"], False)
        self.assertIs(box["autoAllowBashIfSandboxed"], True)
        self.assertIs(box["network"]["strictAllowlist"], True)
        self.assertNotIn("ask", got["permissions"])  # under dontAsk an ask rule is a refusal
        allow, deny = got["permissions"]["allow"], got["permissions"]["deny"]
        self.assertIn(f"Edit(/{self.wt}/**)", allow)
        self.assertFalse([r for r in allow if r in ("Edit", "Write") or r.startswith("Bash")])
        for rule in (
            f"Edit(/{self.wt}/.claude/**)",
            f"Edit(/{self.wt}/.git)",
            f"Edit(/{self.root}/.git/hooks/**)",
            f"Read(/{self.home}/.ssh/**)",
            f"Read(/{self.home}/.netrc)",
            "WebFetch",
            "Bash(git push:*)",
            "Bash(.ravdo/ravdo changelog:*)",
        ):
            self.assertIn(rule, deny)

    def test_only_objects_and_the_own_worktree_folder_stay_writable_in_git(self):
        common = self.root / ".git"
        (common / "MERGE_MSG").write_text(
            "x"
        )  # passing: denied, it would come back as an empty file
        self.assertEqual(self.launch()[0], 0)
        denied = self.settings()["sandbox"]["filesystem"]["denyWrite"]
        self.assertNotIn(str(common / "MERGE_MSG"), denied)
        self.assertEqual((common / "commondir").read_text(), "./.\n")
        held = ("refs", "logs", "packed-refs", "HEAD", "info", "hooks", "config", "index")
        for name in (*held, "commondir"):
            self.assertIn(str(common / name), denied)
        self.assertIn(str(common / "objects" / "info"), denied)
        own = Path(out_of(self.wt, "rev-parse", "--absolute-git-dir"))
        for path in (own / "commondir", own / "gitdir", self.wt / ".git", self.wt / ".claude"):
            self.assertIn(str(path), denied)
        for path in (common, common / "objects", common / "worktrees", own, own / "HEAD"):
            self.assertNotIn(str(path), denied)
        for path in denied:  # a denied path that is missing becomes a placeholder
            self.assertTrue(os.path.lexists(path), path)
        git(self.root, "status")  # the packed-refs launch made is one git reads

    def test_reads_tokens_temp_and_cpu_folders(self):
        self.assertEqual(self.launch()[0], 0)
        got = self.settings()
        box = got["sandbox"]
        reads = box["filesystem"]["denyRead"]
        # The copy still being written is left out: it goes away, and would come back empty.
        hidden = (".claude.json", ".claude.json.tmp.1.old", ".claude/backups", ".netrc", ".ssh")
        home = self.home.resolve()
        reads = [path for path in reads if Path(path).is_relative_to(home)]  # macOS denies more
        self.assertEqual(sorted(reads), [str(home), *(str(self.home / name) for name in hidden)])
        hidden = {e["name"] for e in box["credentials"]["envVars"]}
        self.assertLessEqual(
            {"GH_TOKEN", "SYNTHETIC_API_KEY", "CLAUDE_CODE_MESSAGING_TOKEN"}, hidden
        )
        self.assertFalse(hidden & worker_sandbox.PROVIDER_AUTH)
        self.assertEqual(got["env"]["UV_OFFLINE"], "1")
        tmp = Path(got["env"]["TMPDIR"])
        self.assertTrue(tmp.is_dir())
        self.assertEqual(tmp.stat().st_mode & 0o777, 0o700)
        # Not a fixed /tmp: this suite must also run inside a worker's sandbox.
        self.assertEqual(tmp.parent, Path(tempfile.gettempdir()).resolve())
        self.assertIn(str(self.tmp / "cpu"), box["filesystem"]["allowWrite"])

    def test_home_is_hidden_and_only_what_is_no_credential_is_shown_again(self):
        home = self.home.resolve()
        # Claude Code hides .claude/daemon and .okta itself; showing them would undo that.
        for name in (".claude/daemon", ".claude/shell-snapshots", ".okta", ".cache/uv", "dots"):
            (home / name).mkdir(parents=True)
        for name in (".config/htop", ".config/gh", "src/one", "src/two"):
            (home / name).mkdir(parents=True)
        for name in (".bashrc", "Shot (1).png", ".claude/settings.json", "dots/npmrc", "dots/vim"):
            (home / name).write_text("synthetic\n")
        (home / ".npmrc").symlink_to("dots/npmrc")
        (home / "keys").symlink_to(".ssh")
        opened = [home / "src" / "one" / "tree", home / "src" / "two"]
        opened[0].mkdir()
        (home / "src" / "one" / "beside").mkdir()
        shown = worker_sandbox.shown_in_home(opened)
        names = {path.relative_to(home).as_posix() for path in shown}
        want = {".bashrc", ".cache", ".claude/shell-snapshots", ".config/htop", "dots/vim"}
        self.assertEqual(names, want | {"src/one/beside"})
        for path in shown:  # neither above nor in a credential or a folder the worker writes
            for other in (*opened, *(home / name for name in worker_sandbox.CREDENTIALS)):
                self.assertFalse(path.is_relative_to(other) or other.is_relative_to(path), path)

    def test_the_contract_fits_the_sandbox(self):
        self.assertEqual(self.launch()[0], 0)
        contract = next(c for c in self.calls() if c[:2] == ["agent", "prompt"])[3]
        for phrase in ("detached", "by path", "no network", "CLAUDE.md", "reports/rv-8-task.md"):
            self.assertIn(phrase, contract)
        self.assertIn("Worker launch and watch", (self.wt / "reports/rv-8-task.md").read_text())

    def test_the_task_file_has_the_criteria_of_a_board_that_keeps_them_apart(self):
        listed = [{"text": "It works", "done": False}, {"text": "In the body", "done": True}]
        task = {"title": "T", "body": "- [x] In the body", "criteria": listed}
        text = worker_launch.sandbox_files("RV-8", task)[1]["content"]
        self.assertIn("- [ ] It works", text)
        self.assertEqual(text.count("In the body"), 1)

    def test_launch_refuses_before_anything_when_the_sandbox_cannot_run(self):
        self.sandbox_ready("bubblewrap is missing; install it with: synthetic")
        rc, out, err = self.launch()
        self.assertEqual(rc, 1)
        self.assertIn("install it with: synthetic", err)
        self.assertIn('sandbox = "off"', err)
        self.assertEqual(self.calls(), [])

    def test_a_live_worker_on_the_same_branch_keeps_its_record(self):
        self.assertEqual(self.launch()[0], 0)
        before = worker_state.records(self.root)
        rc, out, err = self.launch()
        self.assertEqual(rc, 1)
        self.assertIn(str(self.wt), err)
        self.assertEqual(worker_state.records(self.root), before)

    def test_a_launcher_that_skips_the_preparation_is_not_a_launch(self):
        with patch.object(launcher, "run_prepare", lambda cfg, req, wt: None):
            rc, out, err = self.launch()
        self.assertEqual(rc, 1)
        self.assertIn("prepare", err)
        self.assertNotIn("launched", out)

    def test_a_failed_preparation_starts_no_agent(self):
        self.wt = self.tmp / "odd [name]"  # rules cannot name this path
        os.environ["FAKE_WT"] = str(self.wt)
        rc, out, err = self.launch()
        self.assertEqual(rc, 1)
        self.assertIn("odd [name]", err)
        self.assertIsNone(self.start())

    def test_codex_keeps_its_branch_and_its_own_sandbox(self):
        self.sandbox_ready("no bubblewrap")
        rc, out, err = self.launch("codex", "gpt-x")
        self.assertEqual(rc, 0, err)
        self.assertEqual(out_of(self.wt, "rev-parse", "--abbrev-ref", "HEAD"), BRANCH)
        self.assertEqual(worker_state.records(self.root), [])

    def test_user_settings_that_leave_the_sandbox_are_named(self):
        user = {"sandbox": {"excludedCommands": ["docker *"]}}
        (self.home / ".claude" / "settings.json").write_text(json.dumps(user))
        rc, out, err = self.launch()
        self.assertEqual(rc, 0, err)
        self.assertIn("docker *", err)


class PlatformTest(SandboxBase):
    """The settings of each platform, from a real worktree and a synthetic shared temp folder."""

    def setUp(self):
        super().setUp()
        self.home = self.home.resolve()
        for name in ("Library/Keychains", "Library/Caches", "Library/Caches/tool"):
            (self.home / name).mkdir(parents=True)
        self.shared = self.tmp.resolve() / "claude-1"
        self.tree = self.home / "trees" / "one.two"
        self.tree.parent.mkdir()
        git(self.root, "worktree", "add", "-q", "--detach", str(self.tree), "main")
        own = worker_sandbox.temp_name(self.tree)
        self.others = [self.shared / name for name in ("-another-project", own + "-2", "tmpabc")]
        self.mine = [self.shared / own, self.shared / "ravdo-rv-8-x"]
        for path in (*self.others, *self.mine):
            path.mkdir(parents=True)
        (self.shared / "loose.json").write_text("synthetic\n")
        (self.shared / "link").symlink_to(self.home)
        self.common = (self.root / ".git").resolve()

    def made(self, platform, **worker):
        cfg = config.Config(self.root, config.merge(self.cfg.data, {"worker": worker}))
        with (
            patch.object(sys, "platform", platform),
            patch.object(worker_sandbox, "shared_temp", return_value=self.shared),
        ):
            return worker_sandbox.settings(cfg, self.tree, self.root / "reports", self.mine[1])

    def files(self, platform, **worker):
        return self.made(platform, **worker)["sandbox"]["filesystem"]

    def test_macos_opens_the_worktree_the_git_folder_and_the_extra_writes_for_reading(self):
        shown = self.files("darwin", sandbox_write=["~/Library/Caches/tool"])["allowRead"]
        for path in (self.tree, self.common, self.home / "Library/Caches/tool"):
            self.assertIn(str(path), shown)

    def test_macos_hides_the_keychains_from_the_shell_and_the_file_tools(self):
        got = self.made("darwin")
        keys = self.home / "Library" / "Keychains"
        box = got["sandbox"]["filesystem"]
        self.assertIn(str(keys), box["denyRead"])
        self.assertIn(f"Read(/{keys}/**)", got["permissions"]["deny"])
        # What is shown again beats what is hidden, so nothing above the folder may be shown.
        for path in map(Path, box["allowRead"]):
            self.assertFalse(keys.is_relative_to(path) or path.is_relative_to(keys), path)
        self.assertIn(str(keys.parent / "Caches"), box["allowRead"])
        with self.assertRaises(worker_state.Refused):
            self.made("darwin", sandbox_write=["~/Library/Keychains"])

    def test_macos_denies_the_temp_folders_of_others_and_never_its_own(self):
        got = self.made("darwin")
        box, deny = got["sandbox"]["filesystem"], got["permissions"]["deny"]
        for path in self.others:
            self.assertIn(str(path), box["denyRead"])
            self.assertIn(str(path), box["denyWrite"])
            self.assertIn(f"Read(/{path}/**)", deny)
            self.assertIn(f"Edit(/{path}/**)", deny)
        for path in (self.shared, *self.mine, self.shared / "link", self.shared / "loose.json"):
            self.assertNotIn(str(path), box["denyRead"] + box["denyWrite"])

    def test_macos_needs_no_shared_temp_folder(self):
        shutil.rmtree(self.shared)
        self.mine[1].mkdir(parents=True)
        self.assertNotIn(str(self.shared), json.dumps(self.files("darwin")["denyRead"]))

    def test_linux_gets_none_of_it(self):
        got = self.made("linux")
        box = got["sandbox"]["filesystem"]
        self.assertNotIn(str(self.shared), json.dumps(box) + json.dumps(got["permissions"]))
        self.assertNotIn("Keychains", json.dumps(got))
        self.assertIn(str(self.home / "Library"), box["allowRead"])
        self.assertNotIn(str(self.tree), box["allowRead"])
        self.assertNotIn(str(self.common), box["allowRead"])

    def test_the_contract_says_what_macos_refuses(self):
        with patch.object(sys, "platform", "linux"):
            self.assertEqual(worker_sandbox.contract(), worker_sandbox.CONTRACT.strip())
        with patch.object(sys, "platform", "darwin"):
            text = worker_sandbox.contract()
        for phrase in ("detached", "no network", "`ps`", "port", "mktemp", "by path"):
            self.assertIn(phrase, text)
        self.assertNotIn("placeholders", text)


class RefusedOnMacosTest(SandboxBase):
    def test_launch_makes_nothing_when_seatbelt_does_not_run(self):
        reason = worker_sandbox.seatbelt(str(self.tmp / "no-such-sandbox-exec"))
        self.assertIn("sandbox-exec", reason)
        self.sandbox_ready(reason)
        before = out_of(self.root, "for-each-ref"), out_of(self.root, "worktree", "list")
        rc, out, err = self.launch()
        self.assertEqual(rc, 1)
        self.assertIn(reason, err)
        self.assertEqual(self.calls(), [])
        after = out_of(self.root, "for-each-ref"), out_of(self.root, "worktree", "list")
        self.assertEqual(after, before)
        self.assertEqual(worker_state.records(self.root), [])

    def test_a_sandbox_that_holds_nothing_or_everything_is_refused(self):
        for body, word in (
            ('shift 4; exec "$@"', "stayed writable"),
            ("echo closed", "no write"),
            ("echo 'sandbox_apply: Operation not permitted' >&2; exit 71", "not permitted"),
        ):
            with self.subTest(body=body):
                fake = self.tmp / "sandbox-exec"
                fake.write_text(f"#!/bin/sh\n{body}\n")
                fake.chmod(0o755)
                self.assertIn(word, worker_sandbox.seatbelt(str(fake)))


class SetupTest(SandboxBase):
    toml = '[commands]\nsetup = "pwd > setup-ran.local.txt"\n'

    def test_setup_runs_in_the_worktree_before_the_worker_goes_offline(self):
        with patch.dict(os.environ, {"RAVDO_ROOT": str(self.root)}):  # as a launcher plugin sees it
            rc, out, err = self.launch()
        self.assertEqual(rc, 0, err)
        self.assertEqual((self.wt / "setup-ran.local.txt").read_text().strip(), str(self.wt))
        self.assertFalse((self.root / "setup-ran.local.txt").exists())

    def test_a_codex_worker_gets_setup_too_since_its_sandbox_is_offline(self):
        rc, out, err = self.launch("codex", "gpt-x")
        self.assertEqual(rc, 0, err)
        self.assertEqual((self.wt / "setup-ran.local.txt").read_text().strip(), str(self.wt))
        self.assertFalse((self.root / "setup-ran.local.txt").exists())
        self.assertEqual(out_of(self.wt, "rev-parse", "--abbrev-ref", "HEAD"), BRANCH)


class FailedSetupTest(SandboxBase):
    toml = '[commands]\nsetup = "exit 3"\n'

    def test_a_failed_setup_is_said_and_the_launch_goes_on(self):
        rc, out, err = self.launch()
        self.assertEqual(rc, 0, err)
        self.assertIn("setup", err)
        self.assertIn(str(self.wt), err)


class OptOutTest(SandboxBase):
    toml = '[worker]\nsandbox = "off"\n'

    def test_opting_out_launches_as_before_and_says_so(self):
        self.sandbox_ready("no bubblewrap")
        rc, out, err = self.launch()
        self.assertEqual(rc, 0, err)
        self.assertEqual(out_of(self.wt, "rev-parse", "--abbrev-ref", "HEAD"), BRANCH)
        self.assertNotIn("--settings", self.start())
        self.assertIn("without the OS sandbox", err)
        shipped = json.loads((self.wt / ".claude/settings.local.json").read_text())
        self.assertIn("ask", shipped["permissions"])


class ConfigTest(SandboxBase):
    def with_worker(self, **keys):
        return config.Config(self.root, config.merge(self.cfg.data, {"worker": keys}))

    def test_an_unknown_mode_is_refused_not_read_as_off(self):
        for value in ("false", False, "no", ""):
            with self.subTest(value=value):
                self.cfg = self.with_worker(sandbox=value)
                rc, out, err = self.launch()
                self.assertEqual(rc, 1)
                self.assertIn("worker.sandbox", err)
                self.assertEqual(self.calls(), [])

    def test_extra_writable_paths_are_made_and_allowed(self):
        cache = self.home / ".cache" / "synthetic"
        self.assertEqual(
            worker_sandbox.extra_writes(self.with_worker(sandbox_write=["~/.cache/synthetic"])),
            [cache],
        )

    def test_extra_writable_paths_never_open_what_the_sandbox_guards(self):
        for path in (
            "relative",
            "/",
            "~",
            "~/.ssh",
            "~/.ssh/sub",
            "~/.claude",
            str(self.root),
            str(self.root / ".git" / "hooks"),
            str(self.root / "reports"),
        ):
            with self.subTest(path=path), self.assertRaises(worker_state.Refused):
                worker_sandbox.extra_writes(self.with_worker(sandbox_write=[path]))
        with self.assertRaises(worker_state.Refused):
            worker_sandbox.extra_writes(self.with_worker(sandbox_write="~/.cache"))

    def test_the_keys_are_known_to_doctor(self):
        raw = {"worker": {"sandbox": "off", "sandbox_write": []}}
        self.assertEqual(doctor_checks.unknown_keys(raw), [])


class SandboxResumeTest(SandboxBase):
    def setUp(self):
        super().setUp()
        os.environ["FAKE_START_TRUST"] = "1"
        self.assertEqual(self.launch()[0], 1)  # stopped at folder trust, already prepared
        self.path = worker_state.folder(self.root, BRANCH) / worker_state.SETTINGS

    def resume(self, argv):
        agent = {"agent": "claude", "agent_status": "idle", "pane_id": "p9"}
        agent |= {"cwd": str(self.wt), "foreground_cwd": str(self.wt)}
        os.environ["FAKE_AGENTS"] = json.dumps([agent] if argv else [])
        os.environ["FAKE_ARGV"] = json.dumps(argv or [])
        return self.run_worker("resume", "8", "claude", "sonnet", "high", "none", "")

    def test_resume_wants_the_sandbox_flags_on_the_running_agent(self):
        flags = worker_sandbox.agent_flags(self.path)
        for argv in (["claude"], ["claude", "--settings", str(self.path)], None):
            with self.subTest(argv=argv):
                rc, out, err = self.resume(argv)
                self.assertEqual(rc, 1)
                self.assertIn(f"--settings {self.path}", err)
                self.assertFalse([c for c in self.calls() if c[:2] == ["agent", "prompt"]])
        rc, out, err = self.resume(["claude", "--model", "sonnet", *flags])
        self.assertEqual(rc, 0, err)
        contract = next(c for c in self.calls() if c[:2] == ["agent", "prompt"])[3]
        self.assertIn("detached", contract)

    def test_resume_refuses_a_worktree_without_its_settings(self):
        self.path.unlink()
        rc, out, err = self.resume(["claude"])
        self.assertEqual(rc, 1)
        self.assertIn(str(self.path), err)


class PreflightTest(unittest.TestCase):
    def test_other_platforms_and_missing_tools_are_named(self):
        with patch.object(sys, "platform", "freebsd14"):
            self.assertIn("Linux and macOS", worker_sandbox.unavailable())
        with (
            patch.object(sys, "platform", "linux"),
            patch.object(worker_sandbox.shutil, "which", return_value=None),
        ):
            found = worker_sandbox.unavailable()
        for word in ("bwrap", "socat", "install"):
            self.assertIn(word, found)

    def test_doctor_reports_without_failing(self):
        cfg = config.Config(Path("/x"), config.DEFAULTS)
        for reason in (None, "bwrap is missing"):
            seen = []
            with patch.object(worker_sandbox, "unavailable", return_value=reason):
                doctor_checks.sandbox_lines(cfg, lambda *a, to=seen, **k: to.append((a, k)))
            (ok, text), kwargs = seen[0]
            self.assertEqual((ok, kwargs), (reason is None, {"required": False}))
            self.assertIn(reason or "runs and holds", text)
        off = config.Config(Path("/x"), {**config.DEFAULTS, "worker": {"sandbox": "off"}})
        with contextlib.redirect_stdout(io.StringIO()) as out:
            doctor_checks.sandbox_lines(off, lambda *a, **k: self.fail("called"))
        self.assertIn("off", out.getvalue())

    def test_doctor_names_what_ran_on_each_platform(self):
        cfg = config.Config(Path("/x"), config.DEFAULTS)
        for platform, name in (("linux", "bubblewrap"), ("darwin", "Seatbelt")):
            seen = []
            with (
                patch.object(sys, "platform", platform),
                patch.object(worker_sandbox, "unavailable", return_value=None),
            ):
                doctor_checks.sandbox_lines(cfg, lambda *a, to=seen, **k: to.append(a))
            self.assertIn(name, seen[0][1])

    def test_doctor_elsewhere_says_launch_refuses_and_names_the_setting(self):
        cfg = config.Config(Path("/x"), config.DEFAULTS)
        seen = []
        with patch.object(sys, "platform", "freebsd14"):
            doctor_checks.sandbox_lines(cfg, lambda *a, **k: seen.append((a, k)))
        (ok, text), kwargs = seen[0]
        self.assertEqual((ok, kwargs), (False, {"required": False}))
        for phrase in ("will refuse", 'sandbox = "off"', "[worker]", "ravdo.toml"):
            self.assertIn(phrase, text)


@unittest.skipUnless(
    sys.platform == "linux" and shutil.which("bwrap") and shutil.which("socat"),
    "bubblewrap and socat are not installed",
)
class LiveProbeTest(unittest.TestCase):
    def test_the_probe_runs_bubblewrap(self):
        reason = worker_sandbox.unavailable()
        if reason and "user namespace" in reason:
            self.skipTest(reason)  # a host or container that forbids them
        self.assertIsNone(reason)


@unittest.skipUnless(sys.platform == "darwin", "Seatbelt is part of macOS")
class LiveSeatbeltTest(unittest.TestCase):
    def test_the_probe_runs_seatbelt(self):
        reason = worker_sandbox.unavailable()
        if reason and "not permitted" in reason:
            self.skipTest(reason)  # this suite runs in a sandbox, which cannot start another
        self.assertIsNone(reason)


if __name__ == "__main__":
    unittest.main()
