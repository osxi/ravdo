"""A whole project whose framework is pinned (ADR-0009 point 8, RV-374): the two switches, `init`,
`upgrade`, `doctor`, the guard and a worker's worktree, with the real framework.

The source is this working tree, committed and tagged in a scratch repository. Nothing here uses
the network or the user's own cache. The entry file itself is in test_pinned_framework.py.
"""

import contextlib
import io
import json
import os
import shutil
import subprocess
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

import support
import test_install
import test_workflow_switch as switch
import upgrade_cases
from ravdo import (
    config,
    init,
    install,
    lock,
    migrations,
    pinned,
    upgrade,
    worker_launch,
    worker_sandbox,
    workflow,
)
from support import slow
from test_install import in_this_process

VERSION, NEXT = init.version(), "99.0.0"
TRACKED = [".ravdo/.gitignore", ".ravdo/pin.json", ".ravdo/ravdo"]
LOCK_SOURCE = "https://example.invalid/ravdo.git"
MIGRATION = f"""VERSION = "{NEXT}"


def apply(project):
    path = project / "ravdo.toml"
    path.write_text(path.read_text() + "# migrated\\n")
    if (project / "docs/product/fail.md").exists():
        raise RuntimeError("synthetic failure")
"""


def build_source(at: Path) -> None:
    """This working tree as a repository with the tag of its version and a newer release."""
    shutil.copytree(upgrade_cases.source_template(VERSION, tag=True), at, symlinks=True)
    env = switch.environment(at.parent)
    switch.write(at, "framework/VERSION", NEXT + "\n")
    switch.write(at, "framework/migrations/0001_next.py", MIGRATION)
    switch.write(at, "framework/docs/process/next.md", "# Next\n")
    with (at / "framework/ravdo").open("a") as fh:
        fh.write("# next\n")
    switch.git(at, "add", "-A", env=env)
    switch.git(at, "commit", "-qm", "next", env=env)
    switch.git(at, "tag", f"v{NEXT}", env=env)
    switch.git(at, "checkout", "-q", f"v{VERSION}", env=env)


def build(at: Path) -> None:
    """test_workflow_switch's project with a committed framework, for one agent only: the install
    then lacks the other agent's worker file, which the release has."""
    with patch.object(switch, "TOML", switch.TOML.replace(', "codex"', "")):
        switch.build(at)
    code = at / "code"
    env = switch.environment(at)
    (code / ".ravdo").unlink()
    install.copy_framework(code, ["claude"])
    lock.write(code, VERSION, LOCK_SOURCE, "1" * 40)
    switch.git(code, "add", "-A", env=env)
    switch.git(code, "commit", "-qm", "Install", env=env)
    support.precompile(code / ".ravdo")


def build_pinned(at: Path) -> None:
    shutil.copytree(support.template(("pinned",), build), at, symlinks=True)
    done = subprocess.run(
        [sys.executable, ".ravdo/ravdo", "workflow", "external", str(at / "workflow")],
        cwd=at / "code",
        env=environment(at),
        capture_output=True,
        text=True,
    )
    assert done.returncode == 0, done.stdout + done.stderr


def environment(at: Path) -> dict[str, str]:
    source = support.template(("pinned source",), build_source)
    return switch.environment(at, RAVDO_CACHE=str(at / "cache"), RAVDO_SOURCE=str(source))


class Base(switch.Base):
    def setUp(self):
        self.home = support.mkdtemp() / "p"
        self.start(build, "pinned")

    def start(self, make, name: str) -> None:
        shutil.rmtree(self.home, ignore_errors=True)
        shutil.copytree(support.template((name,), make), self.home, symlinks=True)
        self.code, self.workflow = self.home / "code", self.home / "workflow"
        self.env = environment(self.home)
        self.source = Path(self.env["RAVDO_SOURCE"])

    def pinned(self) -> None:
        self.start(build_pinned, "switched to a pin")
        self.git(self.code, "config", "ravdo.workflow", str(self.workflow))

    def ravdo(self, *args: str, cwd: Path | None = None, **extra) -> subprocess.CompletedProcess:
        """Always the project's own `.ravdo/ravdo`."""
        env = {k: v for k, v in {**self.env, **extra}.items() if v is not None}
        return subprocess.run(
            [sys.executable, ".ravdo/ravdo", *args],
            cwd=cwd or self.code,
            env=env,
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            timeout=120,
        )

    def tracked(self, root: Path | None = None) -> list[str]:
        return self.git(root or self.code, "ls-files", ".ravdo").splitlines()

    def clean(self, *roots: Path) -> None:
        for root in roots or (self.code, self.workflow):
            self.assertEqual(self.git(root, "status", "--porcelain", "-uall"), "", root)


class SwitchTest(Base):
    def test_a_round_trip_through_the_pin_restores_the_committed_framework(self):
        before = self.git(self.code, "rev-parse", "HEAD").strip()
        self.external()
        self.assertEqual(self.tracked(), TRACKED)
        pin = json.loads((self.code / ".ravdo/pin.json").read_text())
        self.assertEqual(sorted(pin), ["sha256", "version"])
        self.assertEqual(pin["version"], VERSION)
        for text in (self.code / rel for rel in TRACKED[:2]):
            self.assertNotIn(LOCK_SOURCE, text.read_text())
        self.assertTrue((self.code / ".ravdo/worker/codex-worker.rules").is_file())
        self.assertTrue((self.workflow / ".ravdo/lock.json").is_file())
        self.clean()
        self.ok("instructions")
        offline = {"RAVDO_SOURCE": "/nonexistent", "RAVDO_CACHE": "/nonexistent"}
        self.ok("workflow", "internal", **offline)
        self.assertEqual(self.tracked(), TRACKED)  # the pin stays (ADR-0011)
        self.clean()
        self.ok("framework", "commit", **offline)
        self.clean()
        self.assertEqual(self.git(self.code, "diff", before, "HEAD", "--stat"), "")
        self.assertFalse((self.code / ".ravdo/worker/codex-worker.rules").exists())
        self.assertEqual(list((self.code / ".ravdo").glob("*.local.*")), [])

    def test_a_source_without_this_version_is_refused_before_any_change(self):
        cli = self.code / ".ravdo/lib/ravdo/versions.py"
        cli.write_text(cli.read_text() + "# local\n")
        self.git(self.code, "commit", "-qam", "edit")
        err = self.refused("external", str(self.workflow), says="cannot be fetched")
        self.assertIn("lib/ravdo/versions.py", err)
        self.assertIn("ravdo.source", err)

    @slow
    def test_an_install_from_a_commit_without_a_tag_pins_the_commit(self):
        path = self.code / ".ravdo/lock.json"
        commit = self.git(self.source, "rev-parse", f"v{VERSION}").strip()
        path.write_text(path.read_text().replace("1" * 40, commit))
        self.git(self.code, "commit", "-qam", "lock")
        source = self.home / "untagged"
        self.git(self.home, "clone", "-q", str(self.source), str(source))
        self.git(source, "tag", "-d", f"v{VERSION}")
        self.git(self.code, "config", "--global", f"url.{source}.insteadOf", LOCK_SOURCE)
        self.refused("external", str(self.workflow), says=f"git config ravdo.source {LOCK_SOURCE}",
                     RAVDO_SOURCE=None)  # fmt: skip
        self.git(self.code, "config", "ravdo.source", str(source))
        done = self.ravdo("workflow", "external", str(self.workflow), RAVDO_SOURCE=None)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn(f"names commit {commit}", done.stdout)
        self.assertIn("RAVDO_SOURCE", done.stdout)
        pin = json.loads((self.code / ".ravdo/pin.json").read_text())
        self.assertEqual(pin["commit"], commit)
        self.clean()
        named = f"v{VERSION} (commit {commit})"
        self.assertIn(named, self.ok("check", RAVDO_SOURCE=None))
        self.assertIn(named, self.ravdo("doctor", "--offline", RAVDO_SOURCE=None).stdout)

    @slow
    def test_the_locks_own_source_becomes_this_clones_setting(self):
        path = self.code / ".ravdo/lock.json"
        path.write_text(path.read_text().replace(LOCK_SOURCE, "ssh://example.invalid/r.git"))
        self.git(self.code, "commit", "-qam", "lock")
        over = f"url.{self.source.as_uri()}.insteadOf"
        self.git(self.code, "config", "--global", over, "ssh://example.invalid/r.git")
        done = self.ravdo("workflow", "external", str(self.workflow), RAVDO_SOURCE=None)
        self.assertEqual(done.returncode, 0, done.stderr)
        value = self.git(self.code, "config", "--local", "--get", "ravdo.source").strip()
        self.assertEqual(value, "ssh://example.invalid/r.git")
        self.assertIn("ravdo.source", done.stdout)
        self.assertNotIn("example.invalid", (self.code / ".ravdo/pin.json").read_text())

    @slow
    def test_a_failed_switch_puts_the_framework_back(self):
        hook = "#!/bin/sh\necho no >&2\nexit 1\n"
        switch.write(self.code, ".git/hooks/pre-commit", hook, 0o755)
        self.refused("external", str(self.workflow), says="commit")
        self.pinned()
        switch.write(self.workflow, ".git/hooks/pre-commit", hook, 0o755)
        self.refused("internal", says="commit")
        self.assertEqual(self.tracked(), TRACKED)
        self.ok("version")

    @slow
    def test_git_moves_between_the_two_kinds_of_commit(self):
        self.pinned()
        self.ok("version")
        self.git(self.code, "checkout", "-q", "HEAD~1")
        self.assertTrue((self.code / ".ravdo/worker/codex-worker.rules").is_file())  # left over
        self.clean(self.code)
        self.assertIn(".ravdo/lib/ravdo/cli.py", self.tracked())
        self.git(self.code, "checkout", "-q", "main")
        self.assertEqual(self.ok("version", RAVDO_SOURCE="/nonexistent").strip(), VERSION)
        self.clean(self.code)

    @slow
    def test_a_second_clone_and_ci_run_from_the_cache(self):
        self.pinned()
        clone = self.home / "clone"
        self.git(self.home, "clone", "-q", str(self.code), str(clone))
        env = {"RAVDO_SOURCE": "/nonexistent", "RAVDO_WORKFLOW": str(self.workflow)}
        self.assertIn("All checks passed.", self.ok("check", cwd=clone, **env))
        self.clean(clone)


class GuardTest(Base):
    def test_a_tracked_framework_file_or_a_changed_ignore_file(self):
        self.pinned()
        cfg = config.load(self.code, self.workflow)
        with patch.dict(os.environ, self.env, clear=True):
            self.assertEqual(workflow.findings(cfg), [])
            self.git(self.code, "add", "-f", ".ravdo/VERSION")  # as merging an old branch does
            switch.write(self.code, ".ravdo/.gitignore", "*.pyc\n")
            found = "\n".join(workflow.findings(cfg))
        self.assertIn(".ravdo/VERSION", found)
        self.assertIn(".ravdo/.gitignore", found)

    @slow
    def test_check_and_doctor_know_the_pin(self):
        self.pinned()
        self.assertIn("All checks passed.", self.ok("check"))
        out = self.ravdo("doctor", "--offline").stdout
        self.assertIn(f"ok      managed files match .ravdo/pin.json (v{VERSION}", out)
        out = self.ravdo("doctor").stdout
        self.assertIn(f"newer release v{NEXT} available", out)


class WorkerTest(Base):
    def setUp(self):
        super().setUp()
        self.pinned()
        self.tree = self.home / "tree"
        self.git(self.code, "worktree", "add", "-q", "-b", "feat/ab-1-x", str(self.tree))
        # The launch has the main checkout's copy: neither the network nor the cache is needed.
        shutil.rmtree(self.home / "cache")
        self.env["RAVDO_SOURCE"] = "/nonexistent"

    def test_a_new_worktree_has_the_framework_before_its_agent_starts(self):
        """What a launcher runs for a worker without the sandbox."""
        self.ok("worker", "prepare", str(self.tree))
        self.assertTrue((self.tree / ".ravdo/templates/handoff.md").is_file())
        self.assertTrue((self.tree / ".ravdo/presets/python/python-tool").is_file())
        self.clean(self.tree)
        self.assertIn("branch refs/heads/feat/ab-1-x", self.git(self.code, "worktree", "list",
                                                                "--porcelain"))  # fmt: skip

    def test_the_launch_request_asks_for_it_only_with_a_pin(self):
        cfg = config.load(self.code, self.workflow)
        self.assertEqual(worker_launch.unpack_command(cfg)[-2:], ["worker", "prepare"])
        (self.code / ".ravdo/pin.json").unlink()
        self.assertIsNone(worker_launch.unpack_command(cfg))

    @slow
    def test_a_sandboxed_workers_setup_finds_the_presets(self):
        text = (self.workflow / "ravdo.toml").read_text()
        setup = "setup = \"sh -c 'cp .ravdo/presets/python/python-tool found.txt'\"\n"
        (self.workflow / "ravdo.toml").write_text(
            text.replace("[commands]\n", "[commands]\n" + setup)
        )
        cfg = config.load(self.code, self.workflow)
        with (
            patch.dict(os.environ, {**self.env, "HOME": str(self.home)}, clear=True),
            patch.object(worker_sandbox, "FRAMEWORK", self.code / ".ravdo"),
        ):
            worker_sandbox.prepare(cfg, ["AB-1", "feat/ab-1-x", str(self.tree)])
            state = worker_sandbox.worker_state
            path = state.folder(self.code, "feat/ab-1-x") / state.SETTINGS
            settings = json.loads(path.read_text())
            for record in state.records(self.code):
                state.forget(self.code, record)
        self.assertTrue((self.tree / "found.txt").is_file())
        self.assertEqual(settings["env"]["RAVDO_CACHE"], str(self.home / "cache"))


@slow
class UpgradeTest(Base):
    def setUp(self):
        super().setUp()
        self.pinned()

    def test_upgrade_changes_the_pin_and_migrates_the_workflow(self):
        self.assertIn(f"available v{NEXT}", self.ok("upgrade", "--check"))
        attributes = self.code / ".gitattributes"  # as a release without the vendored line left it
        lines = attributes.read_text().splitlines(True)
        attributes.write_text("".join(x for x in lines if "language" not in x and "lingu" not in x))
        self.git(self.code, "commit", "-qm", "Older block", ".gitattributes")
        out = self.ok("upgrade")
        self.assertIn("migrations applied: 0001_next", out)
        self.assertIn(f"commit it there: {self.workflow}", out)
        changed = self.git(self.code, "show", "--name-only", "--format=", "HEAD").splitlines()
        self.assertEqual(changed, [".gitattributes", ".ravdo/pin.json", ".ravdo/ravdo"])
        attr = self.git(self.code, "check-attr", "linguist-vendored", "--", ".ravdo/ravdo")
        self.assertIn("vendored: set", attr)
        self.assertTrue(self.git(self.code, "ls-files", "-s", ".ravdo/ravdo").startswith("100755"))
        self.assertEqual(self.tracked(), TRACKED)
        self.clean(self.code)
        self.assertEqual(json.loads((self.code / ".ravdo/pin.json").read_text())["version"], NEXT)
        self.assertIn("# migrated", (self.workflow / "ravdo.toml").read_text())
        self.assertIn(f"by ravdo {NEXT}", (self.workflow / "AGENTS.md").read_text())
        locked = json.loads((self.workflow / ".ravdo/lock.json").read_text())
        self.assertEqual(locked["version"], NEXT)
        self.assertNotIn(".ravdo/worker/codex-worker.rules", locked["files"])
        self.assertEqual(self.ok("version", RAVDO_SOURCE="/nonexistent").strip(), NEXT)
        self.assertIn("up to date", self.ok("upgrade"))
        self.git(self.workflow, "commit", "-qam", "upgrade")
        self.ok("workflow", "internal")
        self.ok("framework", "commit")
        self.assertIn(f"managed files match {lock.PATH}", self.ravdo("doctor", "--offline").stdout)

    def release_says(self, *flags: str, release: Path | None = None, **env):
        """What the checkout `release` (default: the source, at the installed version) does once
        `upgrade` hands it this project, asked in this process."""
        cfg = config.load(self.code, self.workflow)
        return in_this_process(
            lambda: upgrade.main(cfg, list(flags)),
            {**self.env, **env},
            (release or self.source) / "framework",
        )

    def newer(self) -> Path:
        """A checkout of the newest release."""
        release = self.home / "newer"
        shutil.copytree(self.source, release, symlinks=True)
        self.git(release, "checkout", "-q", f"v{NEXT}")
        return release

    def name_a_commit(self) -> None:
        """Pin the installed version by its commit, with no source named. The public address leads
        to the test's source."""
        public = pinned.entry.PUBLIC
        self.git(self.code, "config", "--global", f"url.{self.source}.insteadOf", public)
        path = self.code / ".ravdo/pin.json"
        commit = self.git(self.source, "rev-parse", f"v{VERSION}").strip()
        path.write_text(json.dumps({**json.loads(path.read_text()), "commit": commit}))
        self.git(self.code, "commit", "-qam", "pin a commit")
        del self.env["RAVDO_SOURCE"]

    def pin_a_commit(self) -> list[str]:
        """name_a_commit(); returns the commands that the refusal of such a pin prints."""
        self.name_a_commit()
        done = self.ravdo("upgrade")
        self.assertEqual((done.returncode, done.stdout), (1, ""), done.stderr)
        return [x.strip() for x in done.stderr.splitlines() if x.startswith("    ")]

    def shell(self, command: str) -> str:
        done = subprocess.run(
            command, shell=True, env=self.env, cwd=self.code, capture_output=True, text=True
        )
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        return done.stdout

    def test_a_refused_pin_with_a_commit_moves_to_the_newest_release(self):
        move, _ = self.pin_a_commit()
        self.git(self.code, "clean", "-fdXq", ".ravdo")  # as in a new clone
        self.assertFalse((self.code / ".ravdo/lib").exists())
        self.shell(move)
        pin = json.loads((self.code / ".ravdo/pin.json").read_text())
        self.assertEqual((pin["version"], sorted(pin)), (NEXT, ["sha256", "version"]))
        self.assertEqual(self.ok("version").strip(), NEXT)
        self.clean(self.code)

    def test_a_refused_pin_with_a_commit_moves_to_the_release_of_its_version(self):
        self.name_a_commit()
        self.assertIn(f"available v{VERSION}", self.release_says("--check").stdout)
        done = self.release_says()
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn(f"Pin the release ravdo v{VERSION}", done.stdout)
        pin = json.loads((self.code / ".ravdo/pin.json").read_text())
        self.assertEqual((pin["version"], sorted(pin)), (VERSION, ["sha256", "version"]))
        self.assertEqual(self.ok("version").strip(), VERSION)
        self.clean(self.code)

    def test_a_refused_pin_with_a_commit_runs_once_its_source_is_named(self):
        _, name = self.pin_a_commit()
        path = self.code / ".ravdo/lib/ravdo/versions.py"
        path.write_text(path.read_text() + "# local\n")  # the refusal does not hide an edit
        done = self.release_says(release=self.newer())
        self.assertEqual((done.returncode, done.stdout), (1, ""))
        self.assertIn("lib/ravdo/versions.py", done.stderr)
        (self.code / ".ravdo/unpacked.local.txt").unlink()
        self.shell(name)
        self.assertEqual(self.ok("version").strip(), VERSION)
        self.ok("upgrade")
        self.assertEqual(self.ok("version").strip(), NEXT)

    def test_a_failed_upgrade_names_what_restores_both_repositories(self):
        switch.write(self.workflow, "docs/product/fail.md", "x\n")
        self.git(self.workflow, "add", "docs/product/fail.md")
        self.git(self.workflow, "commit", "-qm", "fail")
        done = self.ravdo("upgrade")
        self.assertEqual(done.returncode, 1, done.stdout)
        self.assertIn("synthetic failure", done.stderr)
        self.assertNotEqual(self.git(self.workflow, "status", "--porcelain"), "")
        commands = [x.strip() for x in done.stderr.splitlines() if x.startswith("  git -C")]
        self.assertEqual(len(commands), 2, done.stderr)
        for command in commands:
            subprocess.run(command, shell=True, check=True, env=self.env, cwd=self.home)
        self.clean()
        self.assertEqual(self.ok("version", RAVDO_SOURCE="/nonexistent").strip(), VERSION)

    def test_an_interrupted_sync_names_what_restores_both_repositories(self):
        def interrupted(project, *_):
            switch.write(project, "docs/product/half.md", "x\n")
            raise KeyboardInterrupt

        head, err = self.git(self.code, "rev-parse", "HEAD"), io.StringIO()
        with (
            patch.dict(os.environ, self.env, clear=True),
            patch.object(migrations, "run", side_effect=interrupted),
            contextlib.redirect_stderr(err),
        ):
            rc = upgrade.main(config.load(self.code, self.workflow), ["--sync-agents"])
        self.assertEqual(rc, 130, err.getvalue())
        self.assertIn("upgrade stopped by Ctrl-C", err.getvalue())
        self.assertNotEqual(self.git(self.workflow, "status", "--porcelain"), "")
        commands = [x.strip() for x in err.getvalue().splitlines() if x.startswith("  git -C")]
        self.assertEqual(len(commands), 2, err.getvalue())
        for command in commands:
            subprocess.run(command, shell=True, check=True, env=self.env, cwd=self.home)
        self.clean()
        self.assertEqual(self.git(self.code, "rev-parse", "HEAD"), head)

    def test_it_refuses_a_dirty_workflow_folder_and_a_source_that_lacks_the_version(self):
        newer = self.newer()
        switch.write(self.workflow, "docs/product/new.md", "x\n")
        before = self.state()
        done = self.release_says(release=newer)
        self.assertEqual((done.returncode, done.stdout), (1, ""))
        self.assertIn(f"{self.workflow} has uncommitted changes", done.stderr)
        self.assertEqual(self.state(), before)
        (self.workflow / "docs/product/new.md").unlink()
        old = upgrade_cases.source_template(VERSION, tag=True)
        before = self.state()
        done = self.release_says(release=newer, RAVDO_SOURCE=str(old))
        self.assertEqual((done.returncode, done.stdout), (1, ""))
        self.assertIn("cannot be fetched", done.stderr)
        self.assertEqual(self.state(), before)

    def test_sync_agents_without_a_change_in_the_code_repository(self):
        path = self.workflow / "ravdo.toml"
        path.write_text(path.read_text().replace('["claude"]', '["claude", "codex"]'))
        self.git(self.workflow, "commit", "-qam", "agents")
        head = self.git(self.code, "rev-parse", "HEAD")
        out = self.ok("upgrade", "--sync-agents", "--to", VERSION)
        self.assertNotIn("commit '", out)
        self.assertIn("nothing to commit in the code repository", out)
        self.assertEqual(self.git(self.code, "rev-parse", "HEAD"), head)
        self.clean(self.code)

    def test_an_edited_file_stops_every_command_until_the_stamp_is_deleted(self):
        path = self.code / ".ravdo/lib/ravdo/versions.py"
        path.write_text(path.read_text() + "# local\n")
        for args in (["version"], ["upgrade", "--force"]):
            done = self.ravdo(*args)
            self.assertEqual(done.returncode, 1, done.stdout)
            self.assertIn("lib/ravdo/versions.py", done.stderr)
        self.assertIn("# local", path.read_text())
        (self.code / ".ravdo/unpacked.local.txt").unlink()
        self.ok("upgrade")
        self.assertNotIn("# local", path.read_text())
        self.clean(self.code)


@slow
class InitTest(unittest.TestCase):
    def setUp(self):
        self.box = test_install.Sandbox()
        self.addCleanup(self.box.cleanup)
        self.source = support.template(("pinned source",), build_source)
        self.box.env |= {"RAVDO_CACHE": str(self.box.base / "cache")}
        self.target, self.workflow = self.box.base / "app", self.box.base / "workflow"

    def install(self, **env):
        self.box.env |= env
        return self.box.run(
            [str(self.source / "framework/ravdo"), "init", str(self.target), "--yes",
             "--workflow", str(self.workflow)],
            self.box.base,
        )  # fmt: skip

    def test_the_first_commit_holds_only_the_pin(self):
        done = self.install(RAVDO_SOURCE=str(self.source))
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertEqual(self.box.git(self.target, "ls-files", ".ravdo").splitlines(), TRACKED)
        attr = ("check-attr", "linguist-vendored", "--", ".ravdo/ravdo", ".ravdo/pin.json")
        self.assertEqual(self.box.git(self.target, *attr).count("vendored: set"), 2)
        for root in (self.target, self.workflow):
            self.assertEqual(self.box.git(root, "status", "--porcelain", "-uall"), "")
        check = self.box.ravdo(self.target, "check")
        self.assertEqual(check.returncode, 0, check.stdout + check.stderr)

    def test_a_checkout_without_a_network_origin_is_this_clones_source(self):
        self.box.env.pop("RAVDO_SOURCE")
        done = self.install()
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        value = self.box.git(self.target, "config", "--local", "--get", "ravdo.source").strip()
        self.assertEqual(value, str(self.source))
        self.assertIn("ravdo.source", done.stdout)

    def test_a_source_that_cannot_serve_it_is_refused_before_any_write(self):
        self.box.env["RAVDO_SOURCE"] = str(self.box.base / "missing")
        command = [str(self.target), "--yes", "--workflow", str(self.workflow)]
        done = self.box.here(lambda: install.main(command), self.source / "framework")
        self.assertEqual((done.returncode, done.stdout), (1, ""))
        self.assertIn("cannot be fetched", done.stderr)
        self.assertFalse(self.target.exists())
        self.assertFalse(self.workflow.exists())


class DifferencesTest(unittest.TestCase):
    def test_only_another_agents_worker_file_may_be_missing(self):
        theirs = {"lib/a.py": "1 -", "worker/codex-worker.rules": "2 -"}
        self.assertEqual(pinned.differences({"lib/a.py": "1 -"}, theirs), [])
        self.assertEqual(pinned.differences({}, theirs), ["lib/a.py"])
        changed = {**theirs, "worker/codex-worker.rules": "3 -", "extra": "4 -"}
        self.assertEqual(
            pinned.differences(changed, theirs), ["extra", "worker/codex-worker.rules"]
        )


if __name__ == "__main__":
    unittest.main()
