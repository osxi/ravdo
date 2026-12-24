"""`ravdo worker` reports what a running worker command changed in the shared git files (RV-364).

The sandbox holds a file only until git in the main checkout replaces it. These tests write the
files as such a command could, and check that ordinary git use is not reported.
"""

import os
import unittest
from unittest.mock import patch

import support  # noqa: F401
import test_worker as base
from ravdo import worker_state, worker_traces
from test_worker_sandbox import SandboxBase, out_of

git = base.git


class TracesBase(SandboxBase):
    def setUp(self):
        super().setUp()
        patcher = patch.object(worker_traces, "LOOK_AGAIN_SECONDS", 0)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.common = self.root / ".git"
        git(self.root, "tag", "v1")
        git(self.root, "branch", "other")
        (self.root / "second.txt").write_text("second\n")
        git(self.root, "add", "second.txt")
        git(self.root, "commit", "-qm", "second")
        rc, out, err = self.launch()
        self.assertEqual(rc, 0, err)
        self.old = out_of(self.root, "rev-parse", "other")
        self.new = out_of(self.root, "rev-parse", "main")

    def found(self):
        return worker_traces.changes(self.root)

    def rewrite_packed(self, change):
        git(self.root, "pack-refs", "--all")
        packed = self.common / "packed-refs"
        text = packed.read_text()
        self.assertNotEqual(change(text), text)
        packed.write_text(change(text))


class PlantedTest(TracesBase):
    def test_a_moved_packed_branch_is_reported_with_the_way_back(self):
        self.rewrite_packed(
            lambda text: text.replace(
                f"{self.old} refs/heads/other", f"{self.new} refs/heads/other"
            )
        )
        (line,) = self.found()
        for part in ("refs/heads/other", self.old, self.new, "update-ref"):
            self.assertIn(part, line)

    def test_a_removed_packed_branch_is_reported(self):
        self.rewrite_packed(lambda text: text.replace(f"{self.old} refs/heads/other\n", ""))
        (line,) = self.found()
        self.assertIn("refs/heads/other", line)
        self.assertIn(self.old, line)

    def test_a_moved_packed_tag_is_reported(self):
        self.rewrite_packed(
            lambda text: text.replace(f"{self.old} refs/tags/v1", f"{self.new} refs/tags/v1")
        )
        (line,) = self.found()
        self.assertIn("refs/tags/v1", line)

    def test_head_on_another_branch_is_reported(self):
        git(self.root, "checkout", "-q", "other")
        git(self.root, "checkout", "-q", "main")
        (self.common / "HEAD").write_text("ref: refs/heads/other\n")
        self.assertTrue([line for line in self.found() if line.startswith("HEAD")])

    def test_head_on_another_branch_is_reported_without_a_switch_in_the_log(self):
        (self.common / "HEAD").write_text("ref: refs/heads/other\n")
        self.assertTrue([line for line in self.found() if line.startswith("HEAD")])

    def test_a_detached_head_on_another_commit_is_reported(self):
        (self.common / "HEAD").write_text(f"{self.old}\n")
        self.assertTrue([line for line in self.found() if line.startswith("HEAD")])

    def test_staged_content_that_is_not_in_the_main_checkout_is_reported(self):
        blob = out_of(self.wt, "hash-object", "-w", str(self.wt / "ravdo.toml"))
        for path in ("second.txt", "planted.txt"):
            git(self.root, "update-index", "--add", "--cacheinfo", f"100644,{blob},{path}")
        git(self.root, "update-index", "--assume-unchanged", "second.txt")
        (line,) = self.found()
        self.assertIn("second.txt", line)
        self.assertIn("planted.txt", line)

    def test_a_planted_path_leads_no_git_run_outside_the_main_checkout(self):
        os.mkfifo(self.root / "pipe")
        (self.root / "away").symlink_to(self.wt)
        paths = (f"../{self.wt.name}", str(self.wt), "pipe", "away/ravdo.toml", "a/../../x", "")
        with patch.object(worker_traces.subprocess, "run") as run:
            for path in paths:
                with self.subTest(path=path):
                    self.assertIsNone(worker_traces.on_disk(self.root, path))
        run.assert_not_called()

    def test_an_index_git_cannot_read_is_reported(self):
        (self.common / "index").write_bytes(b"x" * 64)
        (line,) = self.found()
        self.assertIn("index", line)

    def test_worker_commands_say_it_on_stderr(self):
        (self.common / "HEAD").write_text("ref: refs/heads/other\n")
        rc, out, err = self.run_worker("read", "8")
        self.assertIn("HEAD", err)
        self.assertIn("refs/heads/other", err)
        self.assertNotIn("refs/heads/other", out)


class OrdinaryUseTest(TracesBase):
    def test_a_fresh_launch_reports_nothing(self):
        self.assertEqual(self.found(), [])

    def test_ordinary_git_use_is_not_reported(self):
        def write(name, text):
            (self.root / name).write_text(text)

        steps = {
            "commit": lambda: git(self.root, "commit", "-q", "--allow-empty", "-m", "c"),
            "switch": lambda: git(self.root, "switch", "-qc", "topic"),
            "rename": lambda: git(self.root, "branch", "-m", "topic", "renamed"),
            "amend": lambda: git(self.root, "commit", "-q", "--allow-empty", "--amend", "-m", "d"),
            "gc": lambda: git(self.root, "gc", "-q"),
            "detach": lambda: git(self.root, "checkout", "-q", "v1"),
            "back": lambda: git(self.root, "checkout", "-q", "main"),
            "rebase": lambda: git(self.root, "rebase", "-q", "main", "other"),
            "delete": lambda: git(self.root, "branch", "-qD", "renamed"),
            "tag": lambda: git(self.root, "tag", "v2"),
            "edit": lambda: write("second.txt", "edited\n"),
            "stash": lambda: git(self.root, "stash", "-q"),
            "pop": lambda: git(self.root, "stash", "pop", "-q"),
            "stage": lambda: git(self.root, "add", "second.txt"),
            "new file": lambda: (write("new file.txt", "x\n"), git(self.root, "add", ".")),
            "remove": lambda: git(self.root, "rm", "-q", "ravdo.toml"),
            "link": lambda: (
                os.symlink("second.txt", self.root / "link"),
                git(self.root, "add", "link"),
            ),
            "worker commit": lambda: git(self.wt, "commit", "-q", "--allow-empty", "-m", "w"),
            "sync": lambda: worker_state.sync(self.root, self.wt),
            "pack": lambda: git(self.root, "pack-refs", "--all"),
        }
        for name, step in steps.items():
            with self.subTest(step=name):
                step()
                self.assertEqual(self.found(), [])

    def test_a_ref_without_a_log_is_not_judged(self):
        (self.common / "logs/refs/heads/other").unlink()
        self.assertEqual(self.found(), [])

    def test_nothing_is_looked_at_and_no_git_runs_once_no_worker_lives(self):
        (self.common / "HEAD").write_text("ref: refs/heads/other\n")
        worker_state.forget(self.root, worker_state.for_worktree(self.root, self.wt))
        with patch.object(worker_traces.subprocess, "run") as run:
            self.assertEqual(self.found(), [])
        run.assert_not_called()


if __name__ == "__main__":
    unittest.main()
