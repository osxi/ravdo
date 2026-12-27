"""A sandboxed worker commits on a detached HEAD: the coordinator moves its branch (RV-343).

Real temp repositories and worktrees. The record that launch leaves is written by hand here.
"""

import contextlib
import io
import subprocess
import unittest
from unittest.mock import patch

import support  # noqa: F401
import test_worker_finish as finish_tests
import test_worker_refresh as refresh_tests
from ravdo import resume, worker_launch, worker_state
from ravdo.telemetry import settings as telemetry_settings
from ravdo.telemetry import sources

BRANCH = "feat/rv-33-slug"
git = finish_tests.git


def detach(root, wt, tip):
    """What launch leaves: the branch at `tip`, HEAD detached with the worker's commits on it."""
    git(wt, "checkout", "-q", "--detach")
    git(root, "update-ref", f"refs/heads/{BRANCH}", tip)
    record = {"task": "RV-33", "branch": BRANCH, "worktree": str(wt), "tip": tip.strip()}
    worker_state.save(root, record)


def plant_submodule(wt, ran):
    """A committed nested repository whose own config runs a command when git looks inside it."""
    git(wt, "init", "-q", "-b", "main", "sub")
    git(
        wt / "sub",
        "-c",
        "user.name=t",
        "-c",
        "user.email=t@t",
        "commit",
        "-qm",
        "s",
        "--allow-empty",
    )
    git(wt, "add", "sub")
    git(wt, "commit", "-qm", "link")
    with (wt / "sub" / ".git" / "config").open("a") as fh:
        fh.write(f'[core]\n\tfsmonitor = "touch {ran}; false"\n')


def branch_tip(root):
    return git(root, "rev-parse", BRANCH).strip()


class DetachedFinishTest(finish_tests.FinishBase):
    def setUp(self):
        super().setUp()
        self.base = git(self.root, "rev-parse", "main").strip()
        detach(self.root, self.wt, self.base)
        self.head = git(self.wt, "rev-parse", "HEAD").strip()

    def assert_nothing_happened(self, result, *phrases):
        rc, out, err = result
        self.assertEqual(rc, 1, out)
        for phrase in phrases:
            self.assertIn(phrase, err)
        self.assertEqual(git(self.root, "rev-parse", "main").strip(), self.base)
        self.assertEqual(self.cli, [])
        self.assertEqual(self.herdr_calls(), [])
        self.assertTrue(self.wt.exists())

    def test_finish_moves_the_branch_merges_and_drops_the_record(self):
        rc, out, err = self.finish("RV-33")
        self.assertEqual(rc, 0, err)
        self.assertTrue((self.root / "b.txt").is_file())
        self.assertEqual(branch_tip(self.root), self.head)
        self.assertFalse(self.wt.exists())
        self.assertEqual(worker_state.records(self.root), [])

    def test_a_changed_acceptance_record_still_stops_finish(self):
        (self.wt / ".ravdo-changelog.json").write_text("{}\n")
        git(self.wt, "add", "-A")
        git(self.wt, "commit", "-qm", "accept")
        self.assert_nothing_happened(self.finish("RV-33"), "--changelog-reviewed")

    def test_a_branch_somebody_moved_stops_finish(self):
        other = git(self.root, "commit-tree", "-p", "main", "-m", "x", "main^{tree}").strip()
        git(self.root, "update-ref", f"refs/heads/{BRANCH}", other)
        self.assert_nothing_happened(self.finish("RV-33"), BRANCH, "moved")
        self.assertEqual(branch_tip(self.root), other)

    def test_history_that_drops_the_launch_commit_stops_finish(self):
        orphan = git(self.root, "commit-tree", "-m", "x", "main^{tree}").strip()
        git(self.wt, "checkout", "-q", "--detach", orphan)
        self.assert_nothing_happened(self.finish("RV-33"), "fast-forward", "worker refresh")
        self.assertEqual(branch_tip(self.root), self.base)

    def test_a_head_the_worker_pointed_at_a_branch_stops_every_command(self):
        git(self.wt, "checkout", "-q", "--detach", "main")
        git(self.wt, "symbolic-ref", "HEAD", "refs/heads/main")
        for verb in ("finish", "close"):
            with self.subTest(verb=verb):
                self.assert_nothing_happened(self.finish("RV-33", verb=verb), "refs/heads/main")

    def test_another_worker_cannot_pose_as_this_task(self):
        other = self.tmp / "other"
        git(self.root, "worktree", "add", "-q", "--detach", str(other), "main")
        worker_state.save(
            self.root,
            {
                "task": "RV-34",
                "branch": "feat/rv-34-x",
                "worktree": str(other),
                "tip": self.base,
            },
        )
        git(other, "symbolic-ref", "HEAD", f"refs/heads/{BRANCH}")
        found = finish_tests.worker_common.find_worker(self.cfg, "RV-33")
        self.assertEqual(found, (BRANCH, self.wt))

    def test_close_refuses_commits_that_are_only_on_the_detached_head(self):
        self.assert_nothing_happened(self.finish("RV-33", verb="close"), "not merged")
        git(self.root, "merge", "-q", "--no-edit", BRANCH)  # the refused close moved the branch
        rc, out, err = self.finish("RV-33", verb="close")
        self.assertEqual(rc, 0, err)
        self.assertTrue((self.root / "b.txt").is_file())
        self.assertFalse(self.wt.exists())

    def test_no_command_runs_a_nested_repositorys_config(self):
        ran = self.tmp / "ran"
        plant_submodule(self.wt, ran)
        git(self.wt, "status", "--porcelain")
        self.assertTrue(ran.exists(), "git no longer does this; the guard can go")
        ran.unlink()
        self.finish("RV-33", verb="close")  # refused: not merged
        self.assertFalse(ran.exists(), "close")
        self.finish("RV-33")  # git itself refuses to remove a worktree with a submodule
        self.assertFalse(ran.exists(), "finish")
        self.assertTrue((self.root / "b.txt").is_file())

    def test_watch_does_not_run_a_nested_repositorys_config(self):
        ran = self.tmp / "ran"
        plant_submodule(self.wt, ran)
        handoff = self.wt / "reports" / "rv-33-handoff.md"
        handoff.parent.mkdir()
        handoff.write_text("HANDOFF COMPLETE\n")
        with (
            patch.object(worker_launch.monitor.Monitor, "call", return_value={"status": "idle"}),
            contextlib.redirect_stdout(io.StringIO()) as out,
        ):
            rc = worker_launch.watch(self.cfg, "rv33", self.wt, handoff, interval=0)
        self.assertEqual(rc, 0)
        self.assertIn("READY: 2 commits", out.getvalue())
        self.assertFalse(ran.exists())

    def test_a_planted_commondir_stops_before_git_runs(self):
        evil = self.tmp / "evil"
        subprocess.run(["cp", "-r", str(self.root / ".git"), str(evil)], check=True)
        with (evil / "config").open("a") as fh:
            fh.write(f'[core]\n\tfsmonitor = "touch {self.tmp}/ran; false"\n')
        (self.root / ".git" / "commondir").write_text(f"{evil}\n")
        for verb in ("finish", "close", "refresh", "commit"):
            with self.subTest(verb=verb):
                rc, out, err = self.finish("RV-33", verb=verb)
                self.assertEqual(rc, 1)
                self.assertIn("commondir", err)
        self.assertFalse((self.tmp / "ran").exists())


class DetachedRefreshTest(refresh_tests.RefreshBase):
    def setUp(self):
        super().setUp()
        detach(self.root, self.wt, git(self.root, "rev-parse", "main").strip())

    def test_refresh_rebases_the_detached_head_and_moves_the_branch(self):
        self.advance_main()
        rc, out, err = self.refresh("RV-33")
        self.assertEqual(rc, 0, err)
        head = git(self.wt, "rev-parse", "HEAD").strip()
        self.assertEqual(branch_tip(self.root), head)
        self.assertEqual(worker_state.records(self.root)[0]["tip"], head)
        self.assertEqual(git(self.wt, "rev-list", "--count", "main..HEAD").strip(), "1")
        self.assertEqual(git(self.wt, "rev-parse", "--abbrev-ref", "HEAD").strip(), "HEAD")

    def test_refresh_does_not_run_a_nested_repositorys_config(self):
        ran = self.root.parent / "ran"
        plant_submodule(self.wt, ran)
        self.advance_main()
        rc, out, err = self.refresh("RV-33")
        self.assertEqual(rc, 0, err)
        self.assertFalse(ran.exists())

    def test_refresh_without_a_newer_base_still_moves_the_branch(self):
        rc, out, err = self.refresh("RV-33")
        self.assertEqual(rc, 0, err)
        self.assertEqual(branch_tip(self.root), git(self.wt, "rev-parse", "HEAD").strip())

    def test_refresh_never_rebases_a_branch_the_worker_pointed_head_at(self):
        git(self.wt, "checkout", "-q", "--detach", "main")
        git(self.wt, "symbolic-ref", "HEAD", "refs/heads/main")
        self.advance_main()
        head = git(self.root, "rev-parse", "main")
        git(self.wt, "reset", "-q", "--hard")
        rc, out, err = self.refresh("RV-33")
        self.assertEqual(rc, 1)
        self.assertIn("refs/heads/main", err)
        self.assertEqual(git(self.root, "rev-parse", "main"), head)


class DetachedReadersTest(refresh_tests.RefreshBase):
    """Commands that took the task from the branch name."""

    def setUp(self):
        super().setUp()
        detach(self.root, self.wt, git(self.root, "rev-parse", "main").strip())

    def test_resume_lists_the_branch(self):
        self.assertIn({"name": "wt", "branch": BRANCH}, resume.worktrees(self.root))

    def test_telemetry_finds_the_task(self):
        main = telemetry_settings.load(self.cfg)
        self.assertIn(self.wt, main.task_checkouts())
        self.assertEqual(main.branch_of(str(self.wt / "src")), BRANCH)
        inside = telemetry_settings.load(refresh_tests.config.Config(self.wt, self.cfg.data))
        self.assertEqual(inside.current_task(), "RV-33")

    def test_a_session_without_a_branch_gets_the_recorded_one(self):
        logs = self.root.parent / "logs"
        (logs / "p").mkdir(parents=True)
        line = f'{{"type": "user", "cwd": "{self.wt}", "gitBranch": "HEAD"}}\n'
        (logs / "p" / "s.jsonl").write_text(line)
        cfg = telemetry_settings.load(self.cfg)
        found = sources.sessions(cfg.owns, logs, logs / "none", branch_of=cfg.branch_of)
        self.assertEqual([s.branch for s in found], [BRANCH])


class StateTest(unittest.TestCase):
    def test_an_unreadable_record_is_skipped(self):
        root = support.mkdtemp()
        git(root, "init", "-q")
        folder = worker_state.folder(root, BRANCH)
        folder.mkdir(parents=True)
        (folder / worker_state.RECORD).write_text("{")
        self.assertEqual(worker_state.records(root), [])

    def test_the_guard_finds_the_repository_above_the_project(self):
        root = support.mkdtemp()
        git(root, "init", "-q")
        project = root / "tools" / "app"
        project.mkdir(parents=True)
        worker_state.guard(project)
        (root / ".git" / "commondir").write_text("elsewhere\n")
        with self.assertRaises(worker_state.Refused):
            worker_state.guard(project)

    def test_no_git_is_no_record(self):
        with patch.object(worker_state.subprocess, "run", side_effect=OSError):
            self.assertIsNone(worker_state.for_worktree(support.mkdtemp(), support.mkdtemp()))


class HeldCommondirTest(unittest.TestCase):
    """The `commondir` file launch puts in the shared git directory, so that no worker can."""

    def setUp(self):
        self.root = support.mkdtemp()
        git(self.root, "init", "-q", "-b", "main")
        git(self.root, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "b",
            "--allow-empty")  # fmt: skip
        self.file = self.root / ".git" / "commondir"

    def record(self, name):
        found = {"task": name, "branch": f"feat/{name}", "worktree": f"/none/{name}", "tip": "x"}
        worker_state.register(self.root, found)
        return found

    def test_git_reads_the_same_repository_with_it(self):
        before = git(self.root, "for-each-ref"), git(self.root, "worktree", "list")
        self.record("a")
        worker_state.guard(self.root)
        self.assertEqual(
            (git(self.root, "for-each-ref"), git(self.root, "worktree", "list")), before
        )
        self.assertEqual(worker_state.main_checkout(self.root), self.root.resolve())
        wt = support.mkdtemp() / "wt"
        git(self.root, "worktree", "add", "-q", "--detach", str(wt))
        worker_state.guard(wt)
        self.assertEqual(worker_state.main_checkout(wt), self.root.resolve())

    def test_it_stays_until_the_last_worker_is_forgotten(self):
        first, second = self.record("a"), self.record("b")
        self.assertEqual(self.file.stat().st_mode & 0o777, 0o644)  # another user's git reads it
        worker_state.forget(self.root, first)
        self.assertTrue(self.file.is_file())
        worker_state.forget(self.root, second)
        self.assertFalse(self.file.exists())
        worker_state.guard(self.root)

    def test_a_damaged_record_counts_as_a_live_worker(self):
        first, second = self.record("a"), self.record("b")
        (worker_state.folder(self.root, second["branch"]) / worker_state.RECORD).write_text("{")
        worker_state.forget(self.root, first)
        self.assertTrue(self.file.is_file())

    def test_anything_else_there_is_refused_and_left_alone(self):
        same = self.root / "same"
        same.write_text("./.\n")
        for name, plant in {
            "other folder": lambda: self.file.write_text("../evil\n"),
            "empty": lambda: self.file.write_text(""),
            "more lines": lambda: self.file.write_text("./.\n\n"),
            "symlink to the same content": lambda: self.file.symlink_to(same),
            "dangling symlink": lambda: self.file.symlink_to(self.root / "none"),
            "folder": lambda: self.file.mkdir(),
        }.items():
            with self.subTest(name):
                plant()
                with self.assertRaisesRegex(worker_state.Refused, "commondir"):
                    worker_state.guard(self.root)
                with self.assertRaisesRegex(worker_state.Refused, "commondir"):
                    worker_state.hold_commondir(self.root)
                worker_state.release_commondir(self.root)
                self.assertTrue(self.file.is_symlink() or self.file.exists())
                self.file.rmdir() if name == "folder" else self.file.unlink()

    def test_a_git_directory_kept_elsewhere_is_guarded_too(self):
        root, kept = support.mkdtemp() / "project", support.mkdtemp() / "kept"
        root.mkdir()
        git(root, "init", "-q", "--separate-git-dir", str(kept))
        worker_state.hold_commondir(root)
        worker_state.guard(root)
        git(root, "status")
        (kept / "commondir").write_text("elsewhere\n")
        with self.assertRaises(worker_state.Refused):
            worker_state.guard(root)


if __name__ == "__main__":
    unittest.main()
