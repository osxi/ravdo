"""`worker finish` checks a slice beside the main checkout before the base branch moves (RV-381).

ravdo's own subcommands run for real here (`setup`, `format`, `check --full`), in scratch projects.
"""

import contextlib
import io
import json
import os
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

import support
import test_worker_finish as finish_tests
from ravdo import config, record_links, records, worker, worker_common, worker_land
from ravdo.telemetry import store

git = finish_tests.git
FAKE_BACKLOG = support.REPO / "tests" / "fixtures" / "fake-backlog"
BRANCH = "feat/rv-8-slice"
LEAK = "leak-patterns.local.txt"
LINKS = "\n".join(record_links.IGNORES) + "\n"
TOML = """[project]
name = "demo"
prefix = "rv"
[worker]
launcher = "headless"
[check]
jobs = ["test"]
[commands]
"""
GOOD = 'format = "true"\ntest = "grep -q GOOD state.txt"\n'
TASK = """---
id: RV-8
title: '[CORE-008] Synthetic slice'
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


def write(where: Path, name: str, text: str) -> None:
    (where / name).parent.mkdir(parents=True, exist_ok=True)
    (where / name).write_text(text)


def head(where: Path) -> str:
    return git(where, "rev-parse", "HEAD").strip()


def commit(where: Path, message: str, **files: str) -> None:
    for name, text in files.items():
        write(where, name.replace("__", "/") + ".txt", text)
    git(where, "add", "-A")
    git(where, "commit", "-qm", message)


def build(at: Path, commands: str) -> None:
    """`repo`, a project with RV-8 on its board and the record index that `check` wants, and the
    worktree of a worker who has yet to commit."""
    root = at / "repo"
    root.mkdir(parents=True)
    git(root, "init", "-q", "-b", "main")
    git(root, "config", "user.name", "t")
    git(root, "config", "user.email", "t@example.invalid")  # privacy-ok
    write(root, "ravdo.toml", TOML + commands)
    write(root, "state.txt", "GOOD\n")
    write(root, ".gitignore", "reports/\ntelemetry/\n*.local.*\n.env\ncache/\n" + LINKS)
    write(root, "backlog/config.yml", 'task_prefix: "rv"\n')
    write(root, "backlog/milestones/m-1 - one.md", "---\nid: m-1\ntitle: One\n---\n")
    write(root, "backlog/tasks/rv-8 - Synthetic-slice.md", TASK)
    (root / ".ravdo").symlink_to(support.REPO / "framework")
    with contextlib.redirect_stdout(io.StringIO()):
        records.main(["sync"], config.load(root), "RV")
    commit(root, "base")
    add_worktree(root, BRANCH)


def add_worktree(root: Path, branch: str) -> Path:
    wt = root.parent / branch.replace("/", "-")
    git(root, "worktree", "add", "-qb", branch, str(wt), "main")
    return wt


class LandBase(unittest.TestCase):
    commands = GOOD
    real = True  # whether `during` runs the subcommands

    def setUp(self):
        self.tmp = support.mkdtemp()
        env = {"RAVDO_BACKLOG_CLI": f"{sys.executable} {FAKE_BACKLOG}"}
        patcher = patch.dict(os.environ, env)
        patcher.start()
        self.addCleanup(patcher.stop)
        for name in ("AGENT_NAME", "RAVDO_ROOT"):
            os.environ.pop(name, None)
        support.copy_repositories(self.tmp, build, self.commands)
        self.root = self.tmp / "repo"
        self.wt = self.tmp / BRANCH.replace("/", "-")
        self.bench = self.tmp / ".ravdo-worktrees/repo/finish-rv-8"

    def write(self, where: Path, name: str, text: str) -> None:
        write(where, name, text)

    def commit(self, where: Path, message: str, **files: str) -> str:
        commit(where, message, **files)
        return head(where)

    def track_link(self, where: Path, number: int, title: str) -> str:
        """Stage a record link, as a branch from before RV-398 has it."""
        rel = f"backlog/decisions/decision-adr-{number} - {title}.md"
        (where / rel).parent.mkdir(parents=True, exist_ok=True)
        (where / rel).symlink_to(f"../../docs/records/adr/000{number}.md")
        git(where, "add", "-f", rel)
        return rel

    def worker(self, branch: str) -> Path:
        return add_worktree(self.root, branch)

    def head(self, where: Path) -> str:
        return head(where)

    def run_finish(self, *args) -> tuple[int, str, str]:
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            rc = worker.main(config.load(self.root), ["finish", *(args or ("RV-8",))])
        return rc, out.getvalue(), err.getvalue()

    def ok(self, *args) -> str:
        rc, out, err = self.run_finish(*args)
        self.assertEqual(rc, 0, out + err + self.log("test"))
        return out

    def refused(self, *args) -> str:
        rc, out, err = self.run_finish(*args)
        self.assertEqual(rc, 1, out + err)
        return err

    def log(self, job: str) -> str:
        path = self.root / f"reports/check/{job}.log"
        return path.read_text() if path.exists() else ""

    def during(self, verb: str, *actions):
        """Run the next action each time finish has started the subcommand `verb`."""
        left, real, self.ran = list(actions), worker_common.run_cli, []

        def cli(cfg, *args):
            self.ran.append(" ".join(args))
            rc = real(cfg, *args) if self.real else 0
            if args[0] == verb and left:
                left.pop(0)()
            return rc

        return patch.object(worker_common, "run_cli", cli)

    def assert_nothing_left(self) -> None:
        self.assertFalse(self.bench.exists())
        self.assertNotIn("finish-", git(self.root, "worktree", "list"))
        self.assertFalse((self.tmp / ".ravdo-worktrees").exists())
        self.assertEqual(git(self.root, "status", "--porcelain"), "")


class FailedCheckTest(LandBase):
    def test_a_failed_check_leaves_the_base_branch_and_a_corrected_slice_lands(self):
        """AC 1 and 2, with the task's reproduction; the store has the failure and the pass."""
        self.commit(self.wt, "work", state="BAD\n")
        base = self.head(self.root)
        err = self.refused()
        self.assertIn("check --full failed", err)
        self.assertEqual(self.head(self.root), base)
        self.assertEqual((self.root / "state.txt").read_text(), "GOOD\n")
        self.assertTrue(self.wt.exists())
        self.assert_nothing_left()
        result = json.loads((self.root / "reports/check/result.json").read_text())
        self.assertEqual(result, {"passed": False, "failed": ["test"], "full": True})
        failed = self.outcomes()["check_full"]
        self.assertEqual((failed["value"], failed["jobs"]), (False, ["test"]))
        self.commit(self.wt, "correction", state="GOOD again\n")
        self.ok()
        found = self.outcomes()
        self.assertIs(found["check_full"]["value"], True)
        self.assertEqual(found["check_failures"]["value"], 1)
        self.assertEqual((self.root / "state.txt").read_text(), "GOOD again\n")
        self.assertEqual(
            git(self.root, "log", "--first-parent", "--format=%s").splitlines(),
            ["Merge branch 'feat/rv-8-slice'", "base"],
        )
        self.assertFalse(self.wt.exists())
        self.assert_nothing_left()

    def outcomes(self) -> dict:
        rows = store.resolve(config.load(self.root)).load(store.OUTCOMES)
        return {key.partition(":")[2]: row for key, row in rows.items()}

    def test_a_failed_job_whose_name_is_no_label_is_still_counted(self):
        self.commit(self.wt, "work", other="someone@corp.test\n")  # privacy-ok
        self.refused()
        found = self.outcomes()
        self.assertEqual(
            (found["check_full"]["value"], found["check_failures"]["value"]), (False, 1)
        )
        self.assertNotIn("jobs", found["check_full"])  # "privacy scan" has a space

    def test_a_telemetry_error_does_not_hide_the_failed_check(self):
        self.commit(self.wt, "work", state="BAD\n")
        with patch.dict(os.environ, {"RAVDO_TELEMETRY_DIR": "state.txt"}):  # a file, not a folder
            err = self.refused()
        self.assertIn("check --full failed", err)
        self.assertIn("could not record the failed check", err)

    @support.slow
    def test_a_second_slice_does_not_merge_on_top_of_a_failed_one(self):
        self.commit(self.wt, "work", state="BAD\n")
        other = self.worker("feat/rv-9-other")
        self.commit(other, "harmless", other="x\n")
        self.refused()
        self.ok("RV-9")
        self.assertEqual((self.root / "state.txt").read_text(), "GOOD\n")

    def test_the_timing_of_a_failed_check_is_kept(self):
        self.commit(self.wt, "work", state="BAD\n")
        self.refused()
        rows = (self.root / "telemetry/timings.jsonl").read_text().splitlines()
        self.assertIn(("test", False, True), [(r["name"], r["ok"], r["full"]) for r in map(
            json.loads, rows)])  # fmt: skip

    def test_an_inherited_root_does_not_send_the_check_to_the_main_checkout(self):
        self.commit(self.wt, "work", state="BAD\n")
        with patch.dict(os.environ, {"RAVDO_ROOT": str(self.root)}):
            self.assertIn("check --full failed", self.refused())


class TreeTest(LandBase):
    """AC 4: the commit that lands is the tree that was checked."""

    commands = (
        'format = "sed -i.local.bak \'s/ *$//\' state.txt"\ntest = "grep -qx GOOD state.txt"\n'
    )

    def test_formatting_changes_land_with_the_merge(self):
        self.commit(self.wt, "work", state="GOOD  \n", more="x\n")
        self.ok()
        self.assertEqual(git(self.root, "show", "HEAD:state.txt"), "GOOD\n")
        self.assert_nothing_left()

    @support.slow
    def test_formatting_after_a_merge_by_hand_lands_too(self):
        link = self.track_link(self.wt, 1, "A")  # and so does the removal of a record link
        self.commit(self.wt, "work", state="GOOD  \n")
        git(self.root, "merge", "-q", "--no-ff", "--no-edit", BRANCH)
        merge = self.head(self.root)
        self.ok()
        self.assertEqual(git(self.root, "show", "HEAD:state.txt"), "GOOD\n")
        self.assertEqual(git(self.root, "rev-parse", "HEAD~2").strip(), merge)
        self.assertNotIn(link, git(self.root, "ls-files", "-z"))

    def test_a_branch_that_renames_and_adds_record_links_merges_without_them(self):
        """Git reports the renamed one as a conflict with its removal on the base branch."""
        old = self.track_link(self.root, 1, "Old")
        self.commit(self.root, "links are tracked")
        git(self.wt, "merge", "-q", "--ff-only", "main")
        git(self.root, "rm", "-q", "--cached", old)
        git(self.root, "commit", "-qm", "links are not tracked")
        git(self.wt, "mv", old, old.replace("Old", "New"))
        self.track_link(self.wt, 2, "Added")
        self.commit(self.wt, "work", more="x\n")
        bench = worker_land.Bench(config.load(self.root), "RV-8", BRANCH, ["backlog"])
        with contextlib.redirect_stdout(io.StringIO()):
            bench.start()
        landed = git(bench.top, "ls-tree", "-r", "--name-only", "HEAD")
        self.assertNotIn("decision-adr", landed)
        self.assertIn("more.txt", landed)
        self.assertEqual(git(bench.top, "status", "--porcelain"), "")
        bench.remove()

    @support.slow
    def test_new_files_of_the_formatter_do_not_land_and_are_not_checked(self):
        text = TOML + 'format = "echo x > made.txt"\ntest = "! test -e made.txt"\n'
        self.write(self.wt, "ravdo.toml", text)
        self.commit(self.wt, "work")
        self.assertIn("made.txt", self.ok())
        self.assertFalse((self.root / "made.txt").exists())

    def test_a_check_that_changes_tracked_files_does_not_land(self):
        text = TOML + 'format = "true"\ntest = "echo changed > state.txt"\n'
        self.write(self.wt, "ravdo.toml", text)
        self.commit(self.wt, "work")
        base = self.head(self.root)
        self.assertIn("state.txt", self.refused())
        self.assertEqual(self.head(self.root), base)


class SetupTest(LandBase):
    commands = (
        'format = "true"\n'
        'setup = "mkdir -p cache && echo tool > cache/tool && echo x >> state.txt"\n'
        'test = "test -f cache/tool && ! grep -q x state.txt"\n'
    )

    def test_setup_prepares_the_worktree_and_its_own_edits_do_not_land(self):
        self.commit(self.wt, "work", more="y\n")
        self.assertIn("state.txt", self.ok())
        self.assertEqual((self.root / "state.txt").read_text(), "GOOD\n")

    def test_a_failed_setup_stops_before_the_check(self):
        self.write(self.wt, "ravdo.toml", TOML + 'setup = "exit 3"\ntest = "true"\n')
        self.commit(self.wt, "work")
        base = self.head(self.root)
        with self.during("check"):
            self.assertIn("setup failed", self.refused())
        self.assertNotIn("check --full", self.ran)
        self.assertEqual(self.head(self.root), base)
        self.assert_nothing_left()


class LocalFilesTest(LandBase):
    """AC 5: what git ignores in the main checkout does not weaken the check."""

    commands = (
        'format = "true"\ntest = "true"\n[check.extra]\n'
        'leak = "python3 .ravdo/lib/ravdo/leak_check.py"\n'
    )

    def test_the_leak_check_uses_the_local_patterns(self):
        self.write(self.root, LEAK, "SYNTHETIC-[0-9]+\n")
        self.commit(self.wt, "work", more="SYNTHETIC-42\n")
        base = self.head(self.root)
        self.assertIn("check --full failed", self.refused())
        self.assertIn("match in tracked content", self.log("leak"))
        self.assertEqual(self.head(self.root), base)

    @support.slow
    def test_a_clean_slice_passes_a_leak_check_that_ran(self):
        self.write(self.root, LEAK, "SYNTHETIC-[0-9]+\n")
        self.commit(self.wt, "work", more="nothing\n")
        self.ok()
        self.assertIn("leak check: clean", self.log("leak"))

    def test_ignored_files_are_copied_and_ignored_folders_are_named(self):
        self.write(self.root, ".env", "A=1\n")
        (self.root / ".env").chmod(0o600)
        self.write(self.root, "secrets/key.local.json", "{}\n")
        self.write(self.root, "cache/deep/.env", "no\n")
        self.write(self.root, "reports/x.local.txt", "no\n")
        (self.root / "link.local.txt").symlink_to("state.txt")
        (self.root / "backlog/decisions").mkdir(exist_ok=True)
        (self.root / "backlog/decisions/decision-adr-1 - A.md").symlink_to("stale.md")
        self.write(self.wt, "taken.local.txt", "branch\n")
        git(self.wt, "add", "-f", "taken.local.txt")
        self.commit(self.wt, "work")
        self.write(self.root, "taken.local.txt", "main\n")
        dest = self.tmp / "dest"
        git(self.root, "worktree", "add", "-q", "--detach", str(dest), BRANCH)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            worker_land.bring_local_files(self.root, dest)
        self.assertEqual((dest / ".env").read_text(), "A=1\n")
        self.assertEqual((dest / ".env").stat().st_mode & 0o777, 0o600)
        self.assertTrue((dest / "secrets/key.local.json").is_file())
        self.assertTrue((dest / "link.local.txt").is_symlink())
        self.assertEqual((dest / "taken.local.txt").read_text(), "branch\n")
        self.assertFalse((dest / "cache").exists())
        self.assertFalse((dest / "backlog/decisions").exists(), "record links stay behind")
        self.assertFalse((dest / "reports").exists())
        self.assertIn("cache/", out.getvalue())

    def test_an_ignored_file_in_a_folder_of_ignored_things_is_listed_once(self):
        """Git names such a folder and then, again, what is in it."""
        self.write(self.root, "tool/x.local.json", "{}\n")
        self.write(self.root, "tool/cache/a", "1\n")
        files, folders = worker_land.ignored(self.root)
        self.assertEqual(files.count("tool/x.local.json"), 1)
        self.assertEqual(folders.count("tool/cache/"), 1)

    def test_a_kept_worktree_gets_the_newest_local_files(self):
        """A conflict keeps the worktree, and the patterns may grow before the next run."""
        dest = self.tmp / "dest"
        git(self.root, "worktree", "add", "-q", "--detach", str(dest), BRANCH)
        self.write(dest, LEAK, "old\n")
        (dest / "link.local.txt").symlink_to("state.txt")
        self.write(self.root, LEAK, "new\n")
        self.write(self.root, "link.local.txt", "a file now\n")
        with contextlib.redirect_stdout(io.StringIO()):
            worker_land.bring_local_files(self.root, dest)
        self.assertEqual((dest / LEAK).read_text(), "new\n")
        self.assertEqual((dest / "link.local.txt").read_text(), "a file now\n")
        self.assertEqual((dest / "state.txt").read_text(), "GOOD\n")

    @support.slow
    def test_what_git_says_on_the_side_is_not_read_as_file_names(self):
        self.write(self.root, LEAK, "SYNTHETIC-[0-9]+\n")
        self.commit(self.wt, "work", more="nothing\n")
        with patch.dict(os.environ, {"GIT_TRACE": "1"}):
            self.ok()

    def test_a_large_ignored_file_is_named_not_copied(self):
        self.write(self.root, "big.local.bin", "x" * 50)
        dest = self.tmp / "dest"
        git(self.root, "worktree", "add", "-q", "--detach", str(dest), BRANCH)
        out = io.StringIO()
        with (
            patch.object(worker_land, "MAX_COPY", 10),
            contextlib.redirect_stdout(out),
        ):
            worker_land.bring_local_files(self.root, dest)
        self.assertFalse((dest / "big.local.bin").exists())
        self.assertIn("big.local.bin", out.getvalue())
