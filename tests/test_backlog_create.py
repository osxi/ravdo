"""The project create helper reserves roadmap ids across the whole board."""

import contextlib
import io
import tempfile
import threading
import unittest
from pathlib import Path
from unittest.mock import patch

import support  # noqa: F401
from ravdo import backlog_create, config  # noqa: E402
from ravdo import dispatch  # noqa: E402


class BacklogCreateTest(unittest.TestCase):
    def test_parallel_creates_check_again_after_the_first_write(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            tasks = root / "backlog/tasks"
            tasks.mkdir(parents=True)
            entered = threading.Event()
            release = threading.Event()
            results = []

            def write():
                entered.set()
                self.assertTrue(release.wait(5))
                (tasks / "rv-1.md").write_text(
                    "---\nid: RV-1\ntitle: '[EN-074] First'\n---\n", encoding="utf-8"
                )
                return 0

            def first():
                results.append(backlog_create.create(["[EN-074] First"], root, write))

            thread = threading.Thread(target=first)
            thread.start()
            try:
                self.assertTrue(entered.wait(5))
                # Release the first writer only once the second caller attempts the lock.
                original_sleep = backlog_create.time.sleep

                def waiting(seconds):
                    release.set()
                    original_sleep(seconds)

                with (
                    patch.object(backlog_create.time, "sleep", side_effect=waiting),
                    contextlib.redirect_stderr(io.StringIO()),
                ):
                    second = backlog_create.create(
                        ["[EN-074] Second"], root, lambda: self.fail("duplicate write")
                    )
                self.assertEqual(second, 1)
            finally:
                release.set()
                thread.join(5)
            self.assertEqual(results, [0])
            self.assertFalse((root / "backlog/.roadmap-create.lock").exists())

    def test_title_options_and_passthrough(self):
        for args in (
            ["[EN-075] New", "--ac", "A criterion"],
            ["--description", "[EN-074] Mention", "--plain", "[EN-075] New"],
            ["--status=To Do", "--", "[EN-075] New"],
        ):
            self.assertEqual(backlog_create.title_from(args), "[EN-075] New")

    def test_unique_create_returns_cli_result_and_releases_lock_on_failure(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "backlog").mkdir()
            self.assertEqual(backlog_create.create(["[EN-075] New"], root, lambda: 7), 7)
            with self.assertRaises(RuntimeError):
                backlog_create.create(
                    ["[EN-075] New"], root, lambda: (_ for _ in ()).throw(RuntimeError())
                )
            self.assertFalse((root / "backlog/.roadmap-create.lock").exists())

    def test_create_refuses_ids_from_active_completed_and_archived_tasks(self):
        for folder, status in (
            ("tasks", "To Do"),
            ("completed", "Done"),
            ("archive/tasks", "Done"),
            ("drafts", "Draft"),
        ):
            with self.subTest(folder=folder), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                tasks = root / "backlog" / folder
                tasks.mkdir(parents=True)
                (tasks / "rv-1.md").write_text(
                    f"---\nid: RV-1\ntitle: '[EN-074] Existing'\nstatus: {status}\n---\n",
                    encoding="utf-8",
                )
                cfg = config.Config(root, config.DEFAULTS)
                with (
                    patch.object(dispatch.shutil, "which", return_value="npx"),
                    patch.object(dispatch.subprocess, "call", return_value=0) as run,
                    contextlib.redirect_stderr(io.StringIO()) as errors,
                ):
                    rc = dispatch.cmd_backlog(cfg, ["task", "create", "[EN-074] New"])
                self.assertEqual(rc, 1)
                run.assert_not_called()
                self.assertIn("EN-074", errors.getvalue())
                self.assertIn("RV-1", errors.getvalue())
