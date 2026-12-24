"""RV-84: harvest gathers worktree timing records; RAVDO_TELEMETRY_DIR redirects the store."""

import json
import os
import unittest
from pathlib import Path
from unittest import mock

import support  # noqa: F401
from ravdo import config, telemetry
from ravdo.telemetry import commands, conformance, store
from test_telemetry import git, make_project, run
from test_telemetry_time import assistant, at, prompt, result, write

OVERRIDE = "RAVDO_TELEMETRY_DIR"


def add_worktree(cfg: config.Config, branch: str) -> Path:
    path = support.mkdtemp() / branch.replace("/", "-")
    git(cfg.root, "worktree", "add", "-q", "-B", branch, str(path))
    return path


def timing(tree: Path, rid: str, task: str | None, **extra) -> None:
    rec = {"id": rid, "kind": "timing", "name": "check", "seconds": 30.0, "ok": True}
    rec.update({"full": False, "task": task, "at": at(50), **extra})
    store.Store(tree).append(store.TIMINGS, rec)


def lines(directory: Path) -> list[dict]:
    """Raw lines, not load(): a duplicate append must show."""
    path = directory / "timings.jsonl"
    return [json.loads(x) for x in path.read_text().splitlines()] if path.exists() else []


def ids(directory: Path) -> list[str]:
    return sorted(r["id"] for r in lines(directory))


class Base(unittest.TestCase):
    def setUp(self):
        patcher = mock.patch.dict(os.environ)
        patcher.start()
        self.addCleanup(patcher.stop)
        os.environ.pop(OVERRIDE, None)
        self.cfg = make_project()
        self.one = add_worktree(self.cfg, "feat/ab-7-thing")
        self.two = add_worktree(self.cfg, "feat/ab-8-other")
        self.logs = support.mkdtemp()
        timing(self.one, "check:one", "AB-7")
        timing(self.two, "check:two", "AB-8")
        self.central = self.cfg.root / "telemetry"

    def harvest(self, which="AB-7"):
        rc, out, err = run(
            self.cfg, ["harvest", which], claude=self.logs / "claude", codex=self.logs / "codex"
        )
        self.assertEqual(rc, 0, err)
        return out


class GatherTest(Base):
    def test_harvest_imports_each_record_once_filtered_to_the_task(self):
        self.assertIn("imported 1 timing record(s)", self.harvest())
        self.assertEqual(ids(self.central), ["check:one"])
        self.assertNotIn("imported", self.harvest())
        self.assertEqual(ids(self.central), ["check:one"])

    def test_all_imports_every_worktree_and_the_main_checkout_once(self):
        other = support.mkdtemp() / "store"
        os.environ[OVERRIDE] = str(other)
        timing(self.cfg.root, "check:main", None)
        self.harvest("--all")
        self.harvest("--all")
        self.assertEqual(ids(other), ["check:main", "check:one", "check:two"])

    def test_a_worktree_on_no_task_branch_is_not_read(self):
        timing(add_worktree(self.cfg, "scratch"), "check:scratch", "AB-7")
        self.harvest("--all")
        self.assertEqual(ids(self.central), ["check:one", "check:two"])

    def test_only_timing_fields_are_imported_and_bad_records_are_skipped(self):
        timing(self.one, "check:extra", "AB-7", note="/synthetic/path", name="a b/c")
        timing(self.one, "check:text", "AB-7", seconds="30")
        timing(self.one, "/synthetic/id", "AB-7")
        (self.two / "telemetry/timings.jsonl").write_bytes(b"\xff\xfe\n")
        self.harvest("--all")
        got = {r["id"]: r for r in lines(self.central)}
        self.assertEqual(sorted(got), ["check:extra", "check:one"])
        self.assertNotIn("note", got["check:extra"])
        self.assertEqual(got["check:extra"]["name"], "unknown")

    def test_the_first_harvest_counts_worktree_check_time(self):
        cwd = str(self.one)
        write(
            self.logs / "claude/proj/s.jsonl",
            [prompt(0, cwd=cwd), assistant(10, "c"), result(60, "c")],
        )
        self.harvest()
        (attempt,) = store.Store(self.cfg.root).load(store.ATTEMPTS).values()
        self.assertEqual(attempt["time"]["check_s"], 30)


class OverrideTest(Base):
    def test_recording_and_harvest_use_the_override_directory(self):
        other = support.mkdtemp() / "store"
        os.environ[OVERRIDE] = str(other)
        telemetry.record_timing(self.cfg, "lint", 1.0, True)
        self.harvest()
        self.assertEqual([r["name"] for r in lines(other)], ["lint", "check"])
        self.assertFalse(self.central.exists())

    def test_a_relative_override_is_relative_to_the_project_root(self):
        os.environ[OVERRIDE] = "elsewhere"
        telemetry.record_timing(self.cfg, "lint", 1.0, True)
        self.assertEqual(len(lines(self.cfg.root / "elsewhere")), 1)

    def test_the_bundled_executable_honors_the_override(self):
        other = support.mkdtemp() / "store"
        os.environ[OVERRIDE] = str(other)
        db = store.resolve(self.cfg)
        db.in_process = False
        self.assertTrue(db.append(store.TIMINGS, {"id": "synthetic"}))
        self.assertEqual(ids(other), ["synthetic"])

    def test_conformance_ignores_the_override_and_restores_it(self):
        other = support.mkdtemp() / "store"
        os.environ[OVERRIDE] = str(other)
        failed = [r for r in conformance.run("jsonl", self.cfg) if not r[1]]
        self.assertEqual(failed, [])
        self.assertFalse(other.exists())
        self.assertEqual(os.environ[OVERRIDE], str(other))

    def test_help_names_the_variable(self):
        self.assertIn(OVERRIDE, commands.USAGE)


if __name__ == "__main__":
    unittest.main()
