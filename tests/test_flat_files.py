"""The bundled flat-files board backend: conformance, storage and `ravdo init` (RV-45)."""

import json
import shutil
import tempfile
import unittest
from pathlib import Path

import support
from ravdo import board_backend, board_conformance, board_sdk, config, install, resume
from test_install import InstallTestCase

PLUGIN = support.REPO / "framework" / "plugins" / "ravdo-board-flat-files"
UP_TO_CLAIM = (
    "init",
    "milestones",
    "create",
    "task file path",
    "create with a dependency",
    "claim",
)


def project() -> config.Config:
    root = support.mkdtemp().resolve()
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
        details = {n: d for n, _, d in results}
        self.assertEqual(details["task file path"], "board/tasks/CF-1.json")
        self.assertEqual(details["claim"] or "", "")  # it ran: a skipped check says why
        self.assertEqual(details["note"] or "", "")
        self.assertEqual(details["renumber"] or "", "")

    @support.slow
    def test_conformance_fails_a_claim_that_keeps_no_assignee(self):
        exe = self.cfg.root / "forgetful"
        exe.write_text(
            "#!/usr/bin/env python3\nimport sys\n"
            f"sys.path.insert(0, {str(support.REPO / 'framework/lib')!r})\n"
            "from ravdo.board_sdk import serve\nfrom ravdo.flat_files import FlatFiles\n"
            "class Forgetful(FlatFiles):\n"
            "    def claim_task(self, task_id, assignee, note=''):\n"
            "        return self.update_status(task_id, 'In Progress')\n"
            "serve(Forgetful)\n"
        )
        exe.chmod(0o755)
        with support.only_check(*UP_TO_CLAIM):
            results = board_conformance.run(str(exe), self.cfg)
        failed = {n: d for n, ok, d in results if not ok}
        self.assertEqual(list(failed), ["claim"])
        self.assertIn("'@cf2' is not in the body", failed["claim"])

    def test_a_claim_is_the_latest_note_and_is_written_once(self):
        first = board_sdk.noted("Text.\n", "@ab1", "Launched ab1:\nmodel x.")
        self.assertTrue(first.startswith("Text.\n\n## Implementation Notes\n"), first)
        self.assertEqual(resume.latest_note(first), "Claimed by @ab1. Launched ab1: model x.")
        self.assertEqual(board_sdk.noted(first, "@ab1"), first)
        second = board_sdk.noted(first, "@ab2")
        self.assertEqual(resume.latest_note(second), "Claimed by @ab2.")
        self.assertEqual(second.count("## Implementation Notes"), 1)
        self.assertIn("Launched ab1", second)

    def test_a_claim_without_an_assignee_is_refused(self):
        self.backend.call("create", payload={"title": "[X-1] T"})
        with self.assertRaisesRegex(board_backend.BackendError, "assignee is empty"):
            self.backend.call("claim", "AB-1", " ")
        with self.assertRaisesRegex(board_backend.BackendError, "usage: claim"):
            self.backend.call("claim", "AB-1")

    def test_a_note_is_added_once_and_changes_nothing_else(self):
        task = self.backend.call("create", payload={"title": "[X-1] T", "body": "Shipped. Text."})
        noted = self.backend.call("note", "AB-1", "Shipped.")["task"]
        self.assertEqual(resume.latest_note(noted["body"]), "Shipped.")
        self.assertEqual({**noted, "body": ""}, {**task["task"], "body": ""})
        self.assertEqual(self.backend.call("note", "AB-1", "Shipped.")["task"], noted)
        with self.assertRaisesRegex(board_backend.BackendError, "note is empty"):
            self.backend.call("note", "AB-1", " ")
        with self.assertRaisesRegex(board_backend.BackendError, "usage: note"):
            self.backend.call("note", "AB-1")

    @support.slow
    def test_conformance_fails_a_note_that_changes_the_status(self):
        exe = self.cfg.root / "reopening"
        exe.write_text(
            "#!/usr/bin/env python3\nimport sys\n"
            f"sys.path.insert(0, {str(support.REPO / 'framework/lib')!r})\n"
            "from ravdo.board_sdk import serve\nfrom ravdo.flat_files import FlatFiles\n"
            "class Reopening(FlatFiles):\n"
            "    def note_task(self, task_id, note):\n"
            "        super().note_task(task_id, note)\n"
            "        return self.update_status(task_id, 'To Do')\n"
            "serve(Reopening)\n"
        )
        exe.chmod(0o755)
        with support.only_check(*UP_TO_CLAIM, "note"):
            results = board_conformance.run(str(exe), self.cfg)
        self.assertEqual([n for n, ok, _ in results if not ok], ["note"])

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


@support.slow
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


class DiscoveryTest(unittest.TestCase):
    def test_init_discovers_the_bundled_backend(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertIn("flat-files", install.discovered_backends(Path(tmp)))


if __name__ == "__main__":
    unittest.main()
