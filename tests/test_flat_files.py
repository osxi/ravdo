"""The bundled flat-files board backend: conformance, storage and `ravdo init` (RV-45)."""

import json
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import support
from ravdo import board_backend, board_conformance, config, install
from test_install import InstallTestCase

PLUGIN = support.REPO / "framework" / "plugins" / "ravdo-board-flat-files"


def project() -> config.Config:
    root = Path(tempfile.mkdtemp()).resolve()
    (root / "ravdo.toml").write_text(
        '[project]\nname = "demo"\nprefix = "AB"\n[board]\nbackend = "flat-files"\n'
    )
    return config.load(root)


class FlatFilesBackendTest(unittest.TestCase):
    def setUp(self):
        self.cfg = project()
        self.addCleanup(shutil.rmtree, self.cfg.root, True)
        self.backend = board_backend.resolve(self.cfg)

    def test_resolves_to_the_bundled_executable(self):
        self.assertEqual(self.backend.name, "flat-files")
        self.assertEqual(self.backend.path.resolve(), PLUGIN.resolve())
        self.assertFalse(self.backend.in_process)

    def test_passes_the_full_conformance_suite_including_concurrent_creates(self):
        results = board_conformance.run("flat-files", self.cfg)
        self.assertEqual([f"{n}: {d}" for n, ok, d in results if not ok], [])
        self.assertIn("concurrent creates of one roadmap id", [n for n, _, _ in results])

    def test_tasks_are_one_readable_json_file_each(self):
        self.backend.call("init", payload={"name": "demo", "prefix": "AB"})
        task = self.backend.call(
            "create", payload={"title": "[X-1] One", "labels": ["lane-core", "size-S"]}
        )["task"]
        stored = self.cfg.root / "board" / "tasks" / f"{task['id']}.json"
        self.assertEqual(json.loads(stored.read_text()), task)
        self.assertEqual(task["id"], "AB-1")

    def test_ids_continue_after_the_highest_number(self):
        for n in (1, 2):
            self.backend.call("create", payload={"title": f"[X-{n}] T"})
        (self.cfg.root / "board" / "tasks" / "AB-1.json").unlink()
        made = self.backend.call("create", payload={"title": "[X-3] T"})["task"]
        self.assertEqual(made["id"], "AB-3")

    def test_init_keeps_an_existing_board(self):
        first = self.backend.call("init", payload={"name": "demo", "prefix": "AB"})["created"]
        self.assertIn("board/milestones.json", first)
        ids = [m["id"] for m in self.backend.call("milestones")["milestones"]]
        self.assertEqual(ids, ["m-1", "m-2"])
        again = self.backend.call("init", payload={"name": "demo", "prefix": "AB"})
        self.assertEqual(again["created"], [])

    def test_validate_reports_a_file_it_cannot_read(self):
        self.backend.call("create", payload={"title": "[X-1] T"})
        (self.cfg.root / "board" / "tasks" / "AB-9.json").write_text("{nope")
        problems = self.backend.call("validate")["problems"]
        self.assertTrue(any("AB-9.json" in p for p in problems), problems)


class FlatFilesInitTest(InstallTestCase):
    def test_init_scaffolds_a_project_whose_ready_check_and_gates_work(self):
        target = self.box.base / "flat"
        self.install_ok(target, "--board-backend", "flat-files")
        self.assertTrue((target / "board" / "milestones.json").is_file())
        self.assertFalse((target / "backlog").exists())
        for cmd in (["ready"], ["check", "--jobs", "2"]):
            done = self.box.ravdo(target, *cmd)
            self.assertEqual(done.returncode, 0, f"{cmd}: {done.stdout}{done.stderr}")
        self.assertIn("HU-001", self.box.ravdo(target, "board", "list").stdout)
        self.assertEqual(self.box.git(target, "status", "--porcelain"), "")
        self.assertIn("board/tasks/", self.box.git(target, "ls-files"))


class BackendQuestionTest(unittest.TestCase):
    def test_the_question_names_the_bundled_backends(self):
        with (
            mock.patch("sys.stdin.isatty", return_value=True),
            mock.patch("builtins.input", return_value="flat-files") as ask,
        ):
            self.assertEqual(install.choose_backend(None), "flat-files")
        self.assertIn("flat-files", ask.call_args.args[0])


if __name__ == "__main__":
    unittest.main()
