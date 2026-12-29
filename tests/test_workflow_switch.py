"""Switching a project between one repository and two (ADR-0009 points 1, 2, 7 and 9, RV-373).

Every project here is a scratch one with its own git config. The `init` tests install for real and
are `support.slow`.
"""

import contextlib
import io
import json
import os
import shutil
import stat
import subprocess
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

import support
import test_install
import upgrade_cases
from ravdo import blocks, config, init, install, record_links, records, worker_linked, workflow
from support import slow

FRAMEWORK = support.REPO / "framework"
STUB = (
    "# Agent instructions\n\n"
    "This project uses ravdo. Run `.ravdo/ravdo instructions` and follow what it prints.\n"
)
OUT = "Move ravdo files out of this repository"
BACK = "Move ravdo files into this repository"
TOML = """[project]
name = "widgets"
prefix = "AB"
agents = ["claude", "codex"]
[check]
jobs = ["test"]
[commands]
test = "true"
[commands.override]
probe = "tools/probe"
"""
TASK = """---
id: AB-1
title: '[CORE-001] First widget'
status: To Do
labels: []
dependencies: []
milestone: m-1
---

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 It works
<!-- AC:END -->
"""
GITCONFIG = (
    "[user]\n\tname = t\n\temail = t@example.invalid\n"  # privacy-ok
    "[init]\n\tdefaultBranch = main\n"
)
# What moves, among the files `build` writes.
MOVED = (
    ".ravdo-docs-budget.json",
    ".ravdo-plugins/ravdo-hello",
    "backlog/milestones/m-1 - one.md",
    "backlog/tasks/ab-1 - first.md",
    "docs/process/charter.md",
    "docs/product/vision.md",
    "docs/records/README.md",
    "ravdo.toml",
    "telemetry/timings.jsonl",
    "tools/probe",
)
STAYS = (".gitattributes", "docs/design.md", "src/a.txt")


def environment(home: Path, **extra) -> dict[str, str]:
    (home / "gitconfig").write_text(GITCONFIG)
    env = {k: v for k, v in os.environ.items() if not k.startswith(("RAVDO_", "GIT_"))}
    env.update(support.SHARE_OFF)
    env.update(support.NO_MAINTENANCE)
    env.update(GIT_CONFIG_GLOBAL=str(home / "gitconfig"), GIT_CONFIG_NOSYSTEM="1", **extra)
    return env


def snapshot(root: Path) -> dict[str, tuple]:
    """Every file and link under `root`, git's own data left out: kind, content, executable."""
    out = {}
    for path in sorted(root.rglob("*")):
        rel = path.relative_to(root).as_posix()
        if rel == ".git" or rel.startswith(".git/") or "__pycache__" in path.parts:
            continue
        if path.is_symlink():
            out[rel] = ("link", os.readlink(path))
        elif path.is_file():
            out[rel] = ("file", path.read_bytes(), bool(path.stat().st_mode & stat.S_IXUSR))
    return out


def files_only(shot: dict) -> dict:
    return {k: v for k, v in shot.items() if not k.startswith("reports/") and k != ".ravdo"}


def write(root: Path, rel: str, text: str, mode: int = 0o644) -> None:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(text.encode("utf-8"))
    path.chmod(mode)


def git(root: Path, *args: str, env: dict | None = None) -> str:
    home = root.parent
    done = subprocess.run(
        ["git", "-C", str(root), *args],
        capture_output=True,
        text=True,
        check=True,
        env=env or environment(home),
    )
    return done.stdout


def build(at: Path) -> None:
    """A committed project with the option off, as `init` and some work leave it."""
    code = at / "code"
    code.mkdir(parents=True)
    env = environment(at)
    git(code, "init", "-q", "-b", "main", env=env)
    (code / ".ravdo").symlink_to(FRAMEWORK)
    write(code, "ravdo.toml", TOML)
    init.apply_blocks(code, config.load(code))
    for name in ("AGENTS.md", "CLAUDE.md"):
        with (code / name).open("a") as fh:
            fh.write(f"\n## Project rules in {name}\n\nKeep the widgets tidy.\n")
    with (code / ".gitignore").open("a") as fh:
        fh.write("\n# the project's own\n/build/\n")
    write(code, "backlog/tasks/ab-1 - first.md", TASK)
    write(code, "backlog/milestones/m-1 - one.md", "---\nid: m-1\ntitle: One\n---\n")
    write(code, "docs/process/charter.md", "# Charter\n")
    write(code, "docs/product/vision.md", "# Vision\n")
    write(code, "docs/design.md", "# The widget's own design\n")
    records.new("adr", "Round widgets", code, today="2026-01-02")
    write(code, ".ravdo-plugins/ravdo-hello", "#!/bin/sh\necho hello\n", 0o755)
    write(code, "tools/probe", "#!/bin/sh\necho probe\n", 0o755)
    write(code, ".ravdo-docs-budget.json", "{}\n")
    write(code, "src/a.txt", "a\n")
    git(code, "add", "-A", env=env)
    git(code, "commit", "-qm", "AB-1: first widget", env=env)
    write(code, "telemetry/timings.jsonl", '{"id": "1", "kind": "timing", "name": "x"}\n')


def build_switched(at: Path) -> None:
    """`build`, then `workflow external`: where every test that is not about that switch starts."""
    shutil.copytree(support.template(("switch",), build), at, symlinks=True)
    command = [sys.executable, str(FRAMEWORK / "ravdo"), "workflow", "external"]
    subprocess.run(
        [*command, str(at / "workflow")],
        cwd=at / "code",
        env=environment(at),
        capture_output=True,
        check=True,
    )


class Base(unittest.TestCase):
    def setUp(self):
        built = support.template(("switch",), build)
        self.home = support.mkdtemp() / "p"
        shutil.copytree(built, self.home, symlinks=True)
        self.code, self.workflow = self.home / "code", self.home / "workflow"
        self.env = environment(self.home)

    def git(self, root: Path, *args: str) -> str:
        return git(root, *args, env=self.env)

    def ravdo(self, *args: str, cwd: Path | None = None, **extra) -> subprocess.CompletedProcess:
        return subprocess.run(
            [sys.executable, str(FRAMEWORK / "ravdo"), *args],
            cwd=cwd or self.code,
            env={**self.env, **extra},
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            timeout=60,
        )

    def ok(self, *args: str, **kw) -> str:
        done = self.ravdo(*args, **kw)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        return done.stdout + done.stderr

    def external(self, dest: Path | str | None = None) -> str:
        return self.ok("workflow", "external", str(dest or self.workflow))

    def switched(self) -> None:
        """A project already switched out, copied from one prepared once: `external` as setup."""
        built = support.template(("switched",), build_switched)
        shutil.rmtree(self.home)
        shutil.copytree(built, self.home, symlinks=True)
        self.git(self.code, "config", "ravdo.workflow", str(self.workflow))

    def link(self) -> str:
        done = subprocess.run(
            ["git", "-C", str(self.code), "config", "--local", "--get", "ravdo.workflow"],
            capture_output=True,
            text=True,
            env=self.env,
        )
        return done.stdout.strip()

    def state(self) -> tuple:
        """All a refusal or a failed switch must leave alone."""
        roots = [self.code, self.workflow]
        return (
            [snapshot(r) if r.exists() else None for r in roots],
            [
                self.git(r, "log", "--all", "--format=%H") if (r / ".git").exists() else None
                for r in roots
            ],
            [
                self.git(r, "status", "--porcelain", "-uall") if (r / ".git").exists() else None
                for r in roots
            ],
            (self.code / ".git/config").read_bytes(),
            (self.code / ".git/info/exclude").read_bytes(),
        )

    def refused(self, *args: str, says: str, **env) -> str:
        before = self.state()
        done = self.ravdo("workflow", *args, **env)
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertIn(says, done.stderr)
        self.assertNotIn("Traceback", done.stderr)
        self.assertEqual(self.state(), before)
        return done.stderr


class RoundTripTest(Base):
    def test_external_moves_the_workflow_and_commits_in_both_repositories(self):
        before = files_only(snapshot(self.code))
        self.switched()
        code, moved = files_only(snapshot(self.code)), snapshot(self.workflow)
        for rel in (*MOVED, "AGENTS.md", "CLAUDE.md"):
            with self.subTest(rel):
                self.assertEqual(moved[rel], before[rel])
        for rel in MOVED:
            self.assertNotIn(rel, code)
        for rel in STAYS:
            self.assertEqual(code[rel], before[rel])
        for name in ("AGENTS.md", "CLAUDE.md"):
            self.assertEqual((self.code / name).read_text(), STUB)
        ignores = (self.code / ".gitignore").read_text()
        self.assertIn("reports/", ignores)
        self.assertIn("/build/", ignores)
        for word in ("telemetry", "backlog", "records"):
            self.assertNotIn(word, ignores)
        for root in (self.code, self.workflow):
            self.assertEqual(self.git(root, "status", "--porcelain", "-uall"), "", root)
        self.assertEqual(self.git(self.code, "log", "-1", "--format=%B").strip(), OUT)
        self.assertNotIn("AB-1", self.git(self.workflow, "log", "--format=%B"))
        tracked = self.git(self.workflow, "ls-files")
        self.assertNotIn("telemetry", tracked)
        self.assertNotIn("ravdo.toml", self.git(self.code, "ls-files"))
        self.assertIn("first widget", self.ok("tasks").lower())

    def test_a_round_trip_restores_the_same_files(self):
        before = files_only(snapshot(self.code))
        self.assertIn("history", self.external())
        self.assertEqual(self.link(), str(self.workflow))
        out = self.ok("workflow", "internal")
        self.assertIn("history", out)
        self.assertEqual(files_only(snapshot(self.code)), before)
        self.assertEqual(self.link(), "")
        self.assertEqual(self.git(self.code, "status", "--porcelain", "-uall"), "")
        self.assertEqual(self.git(self.workflow, "status", "--porcelain", "-uall"), "")
        self.assertEqual(self.git(self.code, "log", "-1", "--format=%B").strip(), BACK)
        self.assertEqual(sorted(snapshot(self.workflow)), [".gitignore"])
        self.assertNotIn("# ravdo:begin", (self.code / ".git/info/exclude").read_text())

    @slow
    def test_out_again_into_the_same_folder(self):
        before = files_only(snapshot(self.code))
        self.switched()
        self.ok("workflow", "internal")
        self.external()
        self.ok("workflow", "internal")
        self.assertEqual(files_only(snapshot(self.code)), before)

    @slow
    def test_what_was_made_while_external_comes_back(self):
        self.switched()
        made = self.ok("records", "new", "cdr", "Square widgets").strip()
        self.assertEqual(self.git(self.code, "status", "--porcelain", "-uall"), "")
        stale = "backlog/decisions/decision-cdr-9 - CDR-0009 Gone.md"
        (self.workflow / stale).symlink_to("../../docs/records/cdr/0009-gone.md")
        self.git(self.workflow, "add", "-A")
        self.git(self.workflow, "commit", "-qm", "record")
        self.assertNotIn("decision-", self.git(self.workflow, "ls-files"))
        self.ok("workflow", "internal")
        self.assertFalse((self.code / stale).is_symlink())
        self.assertTrue((self.code / made).is_file())
        self.assertIn(made, self.git(self.code, "ls-files"))

    @slow
    def test_an_existing_clone_keeps_its_own_files_and_a_relative_path_is_resolved(self):
        self.workflow.mkdir()
        self.git(self.workflow, "init", "-q", "-b", "main")
        write(self.workflow, "README.md", "# Workflow\n")
        self.git(self.workflow, "add", "-A")
        self.git(self.workflow, "commit", "-qm", "start")
        self.external("../workflow")
        self.assertEqual(self.link(), str(self.workflow))
        self.ok("workflow", "internal")
        self.assertEqual((self.workflow / "README.md").read_text(), "# Workflow\n")
        self.assertEqual(self.git(self.workflow, "status", "--porcelain"), "")

    @slow
    def test_a_new_workflow_repository_gets_the_projects_own_identity(self):
        self.git(self.code, "config", "user.name", "local")
        self.git(self.code, "config", "user.email", "local@example.invalid")  # privacy-ok
        (self.home / "gitconfig").write_text("[user]\n\tuseConfigOnly = true\n")
        self.env["GIT_CONFIG_GLOBAL"] = str(self.home / "gitconfig")
        done = self.ravdo("workflow", "external", str(self.workflow))
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertEqual(self.git(self.workflow, "log", "-1", "--format=%an").strip(), "local")

    @slow
    def test_a_claude_md_that_links_to_agents_md_stays_a_link(self):
        (self.code / "CLAUDE.md").unlink()
        (self.code / "CLAUDE.md").symlink_to("AGENTS.md")
        self.git(self.code, "add", "-A")
        self.git(self.code, "commit", "-qm", "link")
        before = files_only(snapshot(self.code))
        self.external()
        self.assertEqual(os.readlink(self.code / "CLAUDE.md"), "AGENTS.md")
        self.assertEqual((self.code / "CLAUDE.md").read_text(), STUB)
        self.assertEqual(os.readlink(self.workflow / "CLAUDE.md"), "AGENTS.md")
        self.ok("check")
        self.ok("workflow", "internal")
        after = files_only(snapshot(self.code))
        # `check` timed its test job while external; those timings come back too.
        self.assertIn(
            before.pop("telemetry/timings.jsonl")[1], after.pop("telemetry/timings.jsonl")[1]
        )
        self.assertEqual(after, before)


class RefusalTest(Base):
    def test_a_dirty_code_checkout(self):
        write(self.code, "new.txt", "new\n")
        self.refused("external", str(self.workflow), says="uncommitted")
        (self.code / "new.txt").unlink()
        self.switched()
        write(self.code, "src/a.txt", "changed\n")
        self.refused("internal", says="uncommitted")

    @slow
    def test_a_dirty_workflow_checkout(self):
        self.switched()
        write(self.workflow, "docs/process/charter.md", "# Changed\n")
        self.refused("internal", says="uncommitted")

    def test_a_worker_record_or_a_worktree(self):
        (self.code / "reports/workers/feat-ab-1-x").mkdir(parents=True)
        self.refused("external", str(self.workflow), says="feat-ab-1-x")
        shutil.rmtree(self.code / "reports")
        tree = self.home / "tree"
        self.git(self.code, "worktree", "add", "-q", "-b", "feat/ab-1-x", str(tree))
        self.refused("external", str(self.workflow), says=str(tree))
        self.git(self.code, "worktree", "remove", str(tree))
        self.switched()
        self.git(self.code, "worktree", "add", "-q", "-b", "feat/ab-1-x", str(tree))
        self.refused("internal", says=str(tree))

    def stopped_finish(self, *load: Path) -> Path:
        """The record `finish` and `close` keep until the board is committed (RV-372)."""
        record = dict.fromkeys(worker_linked.KEYS, "x") | {"task": "AB-1"}
        worker_linked.save(config.load(self.code, *load), record)
        return self.code / worker_linked.FOLDER / "ab-1.json"

    def test_a_stopped_finish_or_close_holds_the_workflow_here(self):
        self.stopped_finish()
        err = self.refused("external", str(self.workflow), says="reports/finish/ab-1.json")
        self.assertIn("worker finish AB-1", err)

    def test_a_stopped_finish_or_close_holds_the_workflow_there(self):
        says = "reports/finish/ab-1.json"
        self.switched()
        self.stopped_finish(self.workflow)
        self.assertIn("worker finish AB-1", self.refused("internal", says=says))
        # as it is found most often: the board is not committed yet, and committing is not the way
        write(self.workflow, "backlog/tasks/ab-1 - first.md", TASK.replace("To Do", "Done"))
        self.assertIn("worker finish AB-1", self.refused("internal", says=says))

    @slow
    def test_from_a_linked_worktree(self):
        tree = self.home / "tree"
        self.git(self.code, "worktree", "add", "-q", "-b", "side", str(tree))
        (tree / ".ravdo").unlink()
        (tree / ".ravdo").symlink_to(FRAMEWORK)
        before = self.state()
        done = self.ravdo("workflow", "external", str(self.workflow), cwd=tree)
        self.assertEqual(done.returncode, 1, done.stdout)
        self.assertIn("main checkout", done.stderr)
        self.assertEqual(self.state(), before)

    @slow
    def test_another_branch_or_a_detached_head(self):
        self.git(self.code, "checkout", "-q", "-b", "side")
        self.refused("external", str(self.workflow), says="main")
        self.git(self.code, "checkout", "-q", "--detach", "main")
        self.refused("external", str(self.workflow), says="main")

    @slow
    def test_a_folder_that_cannot_take_the_workflow(self):
        self.refused("external", str(self.code / "inside"), says="outside")
        self.refused("external", str(self.home), says="outside")
        write(self.workflow, "notes.txt", "x\n")
        self.refused("external", str(self.workflow), says="not a git repository")
        self.git(self.workflow, "init", "-q", "-b", "main")
        self.refused("external", str(self.workflow), says="uncommitted")
        write(self.workflow, "ravdo.toml", "# other\n")
        self.git(self.workflow, "add", "-A")
        self.git(self.workflow, "commit", "-qm", "other")
        self.refused("external", str(self.workflow), says="ravdo.toml")
        self.refused("external", str(self.workflow / "sub"), says="inside another repository")

    def test_the_wrong_direction_and_the_environment_variable(self):
        self.refused("internal", says="already")
        self.refused(
            "external", str(self.workflow), says="RAVDO_WORKFLOW", RAVDO_WORKFLOW=str(self.home)
        )
        self.switched()
        self.refused("external", str(self.home / "other"), says="already")
        self.refused("internal", says="RAVDO_WORKFLOW", RAVDO_WORKFLOW=str(self.workflow))

    @slow
    def test_self_mode(self):
        write(self.code, "ravdo.toml", '[ravdo]\nmode = "self"\n' + TOML)
        self.git(self.code, "commit", "-qam", "self")
        self.refused("external", str(self.workflow), says="self mode")

    @slow
    def test_a_link_that_leaves_the_workflow(self):
        (self.code / "docs/process/design.md").symlink_to("../design.md")
        self.git(self.code, "add", "-A")
        self.git(self.code, "commit", "-qm", "link")
        self.refused("external", str(self.workflow), says="docs/process/design.md")

    @slow
    def test_an_executable_that_could_not_resolve_from_the_workflow(self):
        for value, says in (("../probe", "outside"), (".ravdo/ravdo", ".ravdo")):
            with self.subTest(value):
                write(self.code, "ravdo.toml", TOML.replace("tools/probe", value))
                self.git(self.code, "commit", "-qam", "probe")
                self.refused("external", str(self.workflow), says=says)

    @slow
    def test_internal_will_not_overwrite_a_file_or_a_changed_stub(self):
        self.switched()
        write(self.code, "AGENTS.md", STUB + "Also do this.\n")
        self.git(self.code, "commit", "-qam", "stub")
        self.refused("internal", says="AGENTS.md")
        self.git(self.code, "reset", "-q", "--hard", "HEAD~1")
        write(self.code, "docs/process/charter.md", "# Mine\n")
        self.refused("internal", says="docs/process/charter.md")

    def test_usage(self):
        for args in ([], ["external"], ["internal", "x"], ["sideways"]):
            with contextlib.redirect_stderr(io.StringIO()) as err:
                self.assertEqual(workflow.main(config.load(self.code), args), 2, args)
            self.assertIn("usage: ravdo workflow", err.getvalue())


class FailedSwitchTest(Base):
    def hook(self, root: Path) -> None:
        write(root, ".git/hooks/pre-commit", "#!/bin/sh\necho no >&2\nexit 1\n", 0o755)

    def test_a_failed_code_commit_is_undone_on_the_way_out(self):
        self.hook(self.code)
        self.refused("external", str(self.workflow), says="commit")
        self.assertFalse(self.workflow.exists())

    @slow
    def test_a_failed_workflow_commit_is_undone_on_the_way_back(self):
        self.switched()
        self.hook(self.workflow)
        self.refused("internal", says="commit")


class InstructionsTest(Base):
    def test_without_the_option_it_prints_the_files(self):
        out = self.ok("instructions")
        self.assertIn((self.code / "AGENTS.md").read_text(), out)
        self.assertIn((self.code / "CLAUDE.md").read_text(), out)

    def test_with_the_option_it_prints_the_workflows_files_and_says_where_they_are(self):
        full = [(self.code / n).read_text() for n in ("AGENTS.md", "CLAUDE.md")]
        self.switched()
        for cwd in (self.code, self.code / "src"):
            out = self.ok("instructions", cwd=cwd)
            for text in full:
                self.assertIn(text, out)
            self.assertIn(str(self.workflow), out)
            self.assertNotIn(STUB, out)

    def test_refreshing_the_managed_blocks_leaves_the_stubs(self):
        self.switched()
        agents = self.workflow / "AGENTS.md"
        agents.write_text(agents.read_text().replace("Before you start", "Old heading"))
        ignores = self.workflow / ".gitignore"
        now = ignores.read_text()
        ignores.write_text(now.replace(record_links.IGNORES[0] + "\n", ""))  # an older block
        code = files_only(snapshot(self.code))
        init.apply_blocks(self.code, config.load(self.code, self.workflow))
        self.assertEqual(ignores.read_text(), now)
        self.assertEqual(files_only(snapshot(self.code)), code)
        self.assertIn("Before you start", agents.read_text())
        self.assertIn("Keep the widgets tidy.", agents.read_text())

    @slow
    def test_internal_refreshes_a_block_of_another_version(self):
        self.switched()
        agents = self.workflow / "AGENTS.md"
        old = agents.read_text().replace(f"by ravdo {init.version()}", "by ravdo 0.0.1")
        agents.write_text(old)
        self.git(self.workflow, "commit", "-qam", "old block")
        self.ok("workflow", "internal")
        text = (self.code / "AGENTS.md").read_text()
        self.assertIn(f"by ravdo {init.version()}", text)
        self.assertIn(blocks.MD[0], text)


class GuardTest(Base):
    def setUp(self):
        super().setUp()
        self.switched()

    def findings(self) -> str:
        """What the `workflow` step of `check` reports, without the rest of `check`."""
        with patch.dict(os.environ, self.env, clear=True):
            return "\n".join(workflow.findings(config.load(self.code, self.workflow)))

    def finds(self, *says: str) -> None:
        found = self.findings()
        for text in says:
            self.assertIn(text, found)

    def fails(self, *says: str) -> str:
        done = self.ravdo("check")
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertIn("FAILED: workflow", done.stdout)
        for text in says:
            self.assertIn(text, done.stdout)
        return done.stdout

    def test_it_passes_right_after_the_switch_despite_older_task_ids(self):
        self.assertIn("All checks passed.", self.ok("check"))
        self.assertIn("All checks passed.", self.ok("check"))

    def test_a_tracked_staged_or_unignored_workflow_file(self):
        write(self.code, "docs/records/adr/0001-x.md", "x\n")
        self.assertEqual(self.findings(), "")  # ignored by .git/info/exclude
        self.git(self.code, "add", "-f", "docs/records/adr/0001-x.md")
        # through `check` once, so the step stays wired in
        self.fails("docs/records/adr/0001-x.md", "tracked or staged")
        self.git(self.code, "commit", "-qm", "oops")
        self.finds("tracked or staged")
        self.git(self.code, "reset", "-q", "--hard", "HEAD~1")
        (self.code / ".git/info/exclude").write_text("")
        write(self.code, "ravdo.toml", "x = 1\n")
        self.finds("ravdo.toml", "not ignored")

    @slow
    def test_a_workflow_file_a_custom_name_adds(self):
        write(self.code, "tools/probe", "#!/bin/sh\n")
        self.git(self.code, "add", "-f", "tools/probe")
        self.finds("tools/probe")

    @slow
    def test_a_changed_or_missing_stub(self):
        for name in ("AGENTS.md", "CLAUDE.md"):
            with self.subTest(name):
                write(self.code, name, STUB + "More.\n")
                self.finds(name, "stub")
                (self.code / name).unlink()
                self.finds(name, "stub")
                write(self.code, name, STUB.replace("\n", "\r\n"))  # an autocrlf checkout
                self.assertEqual(self.findings(), "")
                write(self.code, name, STUB)

    def test_git_that_fails_is_not_read_as_nothing_to_report(self):
        with self.assertRaises(install.Refused):
            workflow.live_workers(support.mkdtemp())
        write(self.code, ".git/refs/remotes/origin/gone", "1" * 40 + "\n")
        self.finds("cannot read the unpushed commits")

    def test_a_task_id_in_an_unpushed_commit(self):
        self.git(self.code, "commit", "-q", "--allow-empty", "-m", "Merge branch 'feat/ab-12-x'")
        self.finds("ab-12", "commit")
        self.git(self.code, "commit", "--amend", "-q", "--allow-empty", "-m", "Widgets\n\nAB-12")
        self.finds("AB-12")
        remote = self.home / "remote.git"
        self.git(self.home / "code", "init", "-q", "--bare", str(remote))
        self.git(self.code, "remote", "add", "origin", str(remote))
        self.git(self.code, "push", "-q", "origin", "main")
        self.assertEqual(self.findings(), "")  # pushed: it is history now
        self.git(self.code, "commit", "-q", "--allow-empty", "-m", "Tidy the AB-CD tab-1 UTF-8")
        self.assertEqual(self.findings(), "")


class InitTest(unittest.TestCase):
    def setUp(self):
        self.box = test_install.Sandbox()
        self.addCleanup(self.box.cleanup)
        self.workflow = self.box.base / "workflow"
        source = upgrade_cases.source_template(init.version(), tag=True)  # what a pin is made from
        self.box.env |= {"RAVDO_SOURCE": str(source), "RAVDO_CACHE": str(self.box.base / "cache")}

    def history_paths(self, target: Path) -> set[str]:
        out = self.box.git(target, "log", "--all", "--name-only", "--format=")
        return {line for line in out.splitlines() if line}

    def test_a_folder_inside_the_project_is_refused_before_any_write(self):
        target = self.box.base / "app"
        done = self.box.install(target, "--yes", "--workflow", str(target / "wf"))
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertIn("outside", done.stderr)
        self.assertFalse(target.exists())

    @slow
    def test_the_option_keeps_the_workflow_out_of_the_code_history(self):
        target = self.box.base / "app"
        done = self.box.install(target, "--yes", "--workflow", str(self.workflow))
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        paths = {p for p in self.history_paths(target) if not p.startswith(".ravdo/")}
        self.assertEqual(
            paths, {"AGENTS.md", "CLAUDE.md", ".gitignore", ".gitattributes", "CREDITS.md"}
        )
        self.assertEqual((target / "AGENTS.md").read_text(), STUB)
        for name in self.box.git(target, "ls-files").splitlines():
            if name == ".ravdo/ravdo":  # the framework command is public by design
                continue
            with self.subTest(file=name):
                self.assertNotRegex(
                    name.lower(), r"board|backlog|records|telemetry|ravdo\.toml|slices?|workers?"
                )
                self.assertNotRegex(
                    (target / name).read_text(encoding="utf-8").lower(),
                    r"board|backlog|records|telemetry|ravdo\.toml|slices?|workers?|parallel",
                )
        self.assertTrue((self.workflow / "ravdo.toml").is_file())
        self.assertIn(
            "Working agreements", (self.workflow / "AGENTS.md").read_text(encoding="utf-8")
        )
        self.assertEqual(self.box.git(target, "status", "--porcelain", "-uall"), "")
        self.assertEqual(self.box.git(self.workflow, "status", "--porcelain", "-uall"), "")
        check = self.box.ravdo(target, "check")
        self.assertEqual(check.returncode, 0, check.stdout + check.stderr)
        self.assertIn("Kickoff", self.box.ravdo(target, "tasks").stdout)
        attr = ("check-attr", "linguist-vendored", "--", ".ravdo/ravdo")
        self.assertIn("linguist-vendored: set", self.box.git(target, *attr))
        back = self.box.ravdo(target, "workflow", "internal")
        self.assertEqual(back.returncode, 0, back.stdout + back.stderr)
        self.assertIn("linguist-vendored: set", self.box.git(target, *attr))

    @slow
    def test_an_existing_project_moves_its_instructions_and_warns_about_history(self):
        target = self.box.existing_repo()
        done = self.box.install(target, "--yes", "--workflow", str(self.workflow))
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertIn("history", done.stderr)
        self.assertEqual((target / "AGENTS.md").read_text(), STUB)
        self.assertIn("Keep the widgets tidy.", (self.workflow / "AGENTS.md").read_text())
        check = self.box.ravdo(target, "check")
        self.assertEqual(check.returncode, 0, check.stdout + check.stderr)

    @slow
    def test_a_failed_install_leaves_nothing_in_either_place(self):
        target = self.box.existing_repo()
        hook = target / ".git/hooks/pre-commit"
        hook.write_text("#!/bin/sh\nexit 1\n")
        hook.chmod(0o755)
        before = snapshot(target), (target / ".git/config").read_bytes()
        done = self.box.install(target, "--yes", "--workflow", str(self.workflow))
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertFalse(self.workflow.exists())
        self.assertEqual((snapshot(target), (target / ".git/config").read_bytes()), before)

    @slow
    def test_without_the_option_nothing_changes(self):
        target = self.box.base / "app"
        done = self.box.install(target, "--yes")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertTrue((target / "ravdo.toml").is_file())
        self.assertNotIn("ravdo.workflow", (target / ".git/config").read_text())
        out = json.loads(self.box.ravdo(target, "config", "--json").stdout)
        self.assertEqual(out["project"]["name"], "app")


if __name__ == "__main__":
    unittest.main()
