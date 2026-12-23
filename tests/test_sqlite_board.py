"""The bundled sqlite board backend: conformance, migrations, concurrency and export (RV-47)."""

import concurrent.futures
import json
import os
import shutil
import sqlite3
import unittest
from unittest import mock

import support
from ravdo import board_backend, board_conformance, config, install, plugins, sqlite_board
from test_board_backend import ravdo
from test_install import InstallTestCase

PLUGIN = support.REPO / "framework" / "plugins" / "ravdo-board-sqlite"


def project(backend: str = "sqlite") -> config.Config:
    root = support.mkdtemp().resolve()
    (root / "ravdo.toml").write_text(
        f'[project]\nname = "demo"\nprefix = "AB"\n[board]\nbackend = "{backend}"\n'
    )
    return config.load(root)


class SqliteBackendTest(unittest.TestCase):
    def setUp(self):
        self.cfg = project()
        self.addCleanup(shutil.rmtree, self.cfg.root, True)
        self.backend = board_backend.resolve(self.cfg)
        self.db = self.cfg.root / "board" / "board.sqlite3"

    def test_resolves_to_the_bundled_executable(self):
        self.assertEqual(self.backend.name, "sqlite")
        self.assertEqual(self.backend.path.resolve(), PLUGIN.resolve())
        self.assertFalse(self.backend.in_process)

    def test_passes_the_full_conformance_suite_including_concurrent_creates(self):
        results = board_conformance.run("sqlite", self.cfg)
        self.assertEqual([f"{n}: {d}" for n, ok, d in results if not ok], [])
        self.assertIn("concurrent creates of one roadmap id", [n for n, _, _ in results])

    def test_concurrent_creates_of_distinct_roadmap_ids_all_land(self):
        def create(n):
            return self.backend.call("create", payload={"title": f"[X-{n}] T{n}"})["task"]["id"]

        with concurrent.futures.ThreadPoolExecutor(8) as pool:
            ids = list(pool.map(create, range(1, 9)))
        self.assertEqual(sorted(ids, key=lambda i: int(i[3:])), [f"AB-{n}" for n in range(1, 9)])
        listed = self.backend.call("list")["tasks"]
        self.assertEqual(len(listed), 8)

    def test_tasks_are_stored_in_normalized_tables(self):
        task = self.backend.call(
            "create",
            payload={
                "title": "[X-1] One",
                "labels": ["lane-core", "size-S", "P1"],
                "dependencies": ["AB-7"],
                "criteria": ["first", "second"],
                "priority": "high",
                "body": "text",
            },
        )["task"]
        self.assertEqual(task["id"], "AB-1")
        self.assertEqual((task["lane"], task["size"]), ("core", "S"))
        self.assertIs(task["archived"], False)
        self.assertEqual(
            task["criteria"], [{"text": "first", "done": False}, {"text": "second", "done": False}]
        )
        with sqlite3.connect(self.db) as db:
            labels = [r[0] for r in db.execute("SELECT label FROM labels ORDER BY position")]
            criteria = db.execute("SELECT count(*) FROM criteria").fetchone()[0]
        self.assertEqual(labels, ["lane-core", "size-S", "P1"])
        self.assertEqual(criteria, 2)
        self.assertEqual(self.backend.call("get", "ab-1")["task"], task)

    def test_reads_on_a_missing_database_do_not_create_it(self):
        self.assertEqual(self.backend.call("list")["tasks"], [])
        self.assertEqual(self.backend.call("validate")["problems"], [])
        self.assertEqual(self.backend.call("milestones")["milestones"], [])
        self.assertFalse(self.db.exists())

    def test_ids_continue_after_the_highest_number(self):
        for n in (1, 2):
            self.backend.call("create", payload={"title": f"[X-{n}] T"})
        with sqlite3.connect(self.db) as db:
            db.execute("DELETE FROM tasks WHERE id = 'AB-1'")
        made = self.backend.call("create", payload={"title": "[X-3] T"})["task"]
        self.assertEqual(made["id"], "AB-3")

    def test_init_seeds_milestones_and_keeps_an_existing_board(self):
        first = self.backend.call("init", payload={"name": "demo", "prefix": "AB"})["created"]
        self.assertEqual(first, ["board/board.sqlite3"])
        ids = [m["id"] for m in self.backend.call("milestones")["milestones"]]
        self.assertEqual(ids, ["m-1", "m-2"])
        again = self.backend.call("init", payload={"name": "demo", "prefix": "AB"})
        self.assertEqual(again["created"], [])

    def test_update_status_persists(self):
        self.backend.call("create", payload={"title": "[X-1] T"})
        self.backend.call("update-status", "AB-1", "Done")
        self.assertEqual(self.backend.call("get", "AB-1")["task"]["status"], "Done")


class MigrationTest(unittest.TestCase):
    def setUp(self):
        self.cfg = project()
        self.addCleanup(shutil.rmtree, self.cfg.root, True)
        self.env = mock.patch.dict(os.environ, {"RAVDO_ROOT": str(self.cfg.root)})
        self.env.start()
        self.addCleanup(self.env.stop)
        self.db = self.cfg.root / "board" / "board.sqlite3"

    def board(self) -> sqlite_board.SqliteBoard:
        board = sqlite_board.SqliteBoard()
        board.root = self.cfg.root
        return board

    def version(self) -> int:
        with sqlite3.connect(self.db) as db:
            return db.execute("PRAGMA user_version").fetchone()[0]

    def test_a_new_database_is_at_the_latest_schema_version(self):
        self.board().init("demo", "AB")
        self.assertEqual(self.version(), len(sqlite_board.MIGRATIONS))

    def test_a_new_migration_step_runs_once_and_keeps_the_data(self):
        board = self.board()
        board.init("demo", "AB")
        with sqlite3.connect(self.db) as db:
            db.execute(
                "INSERT INTO tasks (number, id, title, roadmap, status) "
                "VALUES (1, 'AB-1', '[X-1] Kept', 'X-1', 'To Do')"
            )
        step = ("ALTER TABLE tasks ADD COLUMN note TEXT",)
        latest = len(sqlite_board.MIGRATIONS) + 1
        with mock.patch.object(sqlite_board, "MIGRATIONS", [*sqlite_board.MIGRATIONS, step]):
            self.assertEqual(board.get_task("AB-1")["title"], "[X-1] Kept")
            self.assertEqual(self.version(), latest)
            board.list_tasks()  # a second open does not run the step again
        with sqlite3.connect(self.db) as db:
            columns = [r[1] for r in db.execute("PRAGMA table_info(tasks)")]
        self.assertEqual(columns.count("note"), 1)

    def test_a_database_newer_than_the_code_is_refused(self):
        self.board().init("demo", "AB")
        with sqlite3.connect(self.db) as db:
            db.execute("PRAGMA user_version = 99")
        with self.assertRaisesRegex(sqlite_board.Failure, "schema version 99"):
            self.board().list_tasks()


def two_tasks(path) -> None:
    """The board the export tests start from: each step is one start of the backend."""
    cfg = project()
    backend = board_backend.resolve(cfg)
    backend.call("init", payload={"name": "demo", "prefix": "AB"})
    backend.call(
        "create",
        payload={
            "title": "[X-1] One",
            "labels": ["lane-core"],
            "criteria": ["a", "b"],
            "milestone": "m-1",
            "body": "body",
        },
    )
    backend.call(
        "create",
        payload={"title": "[X-2] Two", "dependencies": ["AB-1"], "priority": "low"},
    )
    backend.call("update-status", "AB-2", "In Progress")
    with sqlite3.connect(cfg.root / "board" / "board.sqlite3") as db:
        db.execute("UPDATE criteria SET done = 1 WHERE text = 'b'")
    shutil.copytree(cfg.root, path)


class ExportTest(unittest.TestCase):
    def setUp(self):
        self.cfg = project()
        self.addCleanup(shutil.rmtree, self.cfg.root, True)
        self.backend = board_backend.resolve(self.cfg)
        built = support.template(("two-tasks",), two_tasks)
        shutil.copytree(built, self.cfg.root, dirs_exist_ok=True)

    def test_export_round_trips_through_the_flat_files_backend(self):
        out = self.backend.call("export", "out")
        self.assertEqual(out["exported"], 2)
        dest = self.cfg.root / "out"
        flat = project("flat-files")
        self.addCleanup(shutil.rmtree, flat.root, True)
        shutil.copytree(dest / "board", flat.root / "board")
        other = board_backend.resolve(flat)
        self.assertEqual(other.call("list")["tasks"], self.backend.call("list")["tasks"])
        self.assertEqual(other.call("milestones"), self.backend.call("milestones"))
        self.assertEqual(other.call("validate")["problems"], [])
        stored = json.loads((dest / "board" / "tasks" / "AB-1.json").read_text())
        self.assertEqual(stored, self.backend.call("get", "AB-1")["task"])

    def test_export_then_import_into_a_fresh_sqlite_board_round_trips(self):
        self.backend.call("export", "out")
        fresh = project()
        self.addCleanup(shutil.rmtree, fresh.root, True)
        shutil.copytree(self.cfg.root / "out", fresh.root / "in")
        other = board_backend.resolve(fresh)
        self.assertEqual(other.call("import", "in")["imported"], 2)
        original = self.backend.call("list")["tasks"]
        self.assertEqual(original[0]["criteria"][1], {"text": "b", "done": True})
        self.assertEqual(other.call("list")["tasks"], original)
        self.assertEqual(other.call("milestones"), self.backend.call("milestones"))
        made = other.call("create", payload={"title": "[X-3] Next"})["task"]
        self.assertEqual(made["id"], "AB-3")

    def test_import_refuses_a_board_that_already_holds_tasks(self):
        self.backend.call("export", "out")
        with self.assertRaisesRegex(board_backend.BackendError, "already holds tasks"):
            self.backend.call("import", "out")

    def test_export_through_ravdo_board(self):
        done = ravdo(self.cfg.root, "board", "export", "dump")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertEqual(json.loads(done.stdout)["exported"], 2)
        self.assertTrue((self.cfg.root / "dump" / "board" / "milestones.json").is_file())

    def test_export_refuses_a_target_that_already_holds_tasks(self):
        self.backend.call("export", "out")
        with self.assertRaisesRegex(board_backend.BackendError, "already holds tasks"):
            self.backend.call("export", "out")


@support.slow
class SqliteInitTest(InstallTestCase):
    def test_init_scaffolds_a_project_whose_ready_check_and_gates_work(self):
        target = self.box.base / "sql"
        self.install_ok(target, "--board-backend", "sqlite")
        self.assertTrue((target / "board" / "board.sqlite3").is_file())
        self.assertFalse((target / "backlog").exists())
        for cmd in (["ready"], ["check", "--jobs", "2"]):
            done = self.box.ravdo(target, *cmd)
            self.assertEqual(done.returncode, 0, f"{cmd}: {done.stdout}{done.stderr}")
        self.assertIn("HU-001", self.box.ravdo(target, "board", "list").stdout)
        self.assertEqual(self.box.git(target, "status", "--porcelain"), "")
        self.assertIn("board/board.sqlite3", self.box.git(target, "ls-files"))


class DiscoveryTest(unittest.TestCase):
    def test_bundled_executable_is_discovered_and_executable(self):
        self.assertTrue(plugins.executable(PLUGIN))
        self.assertIn("sqlite", install.discovered_backends(support.mkdtemp()))


if __name__ == "__main__":
    unittest.main()
