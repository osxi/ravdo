import contextlib
import io
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import support
from ravdo import board


def task(n: int, status: str = "To Do", labels=(), deps=(), priority="medium") -> dict:
    return {
        "id": f"RV-{n}",
        "title": f"t{n}",
        "status": status,
        "priority": priority,
        "labels": list(labels),
        "dependencies": list(deps),
        "milestone": "m-1",
    }


def titled(n: int, title: str, status: str = "To Do", criteria: bool = True) -> dict:
    return {**task(n, status), "title": title, "criteria": criteria}


def tasks(*ts: dict) -> dict[str, dict]:
    return {t["id"]: t for t in ts}


class BoardTest(unittest.TestCase):
    def setUp(self):
        # These board-only tests must not probe a real browser on the repository's port.
        browser = patch.object(board.backlog_browser, "warning", return_value=None)
        browser.start()
        self.addCleanup(browser.stop)
        # ready also lists proposed records from the root; keep these tests off the real ones.
        patcher = patch.object(board.records, "proposed", return_value=[])
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_ready_leaves_out_tasks_waiting_on_the_human(self):
        b = tasks(task(1), task(2, labels=["needs-decision"]))
        self.assertEqual([t["id"] for t in board.ready(b)], ["RV-1"])

    def test_ready_waits_for_dependencies_and_sorts_by_priority_then_number(self):
        b = tasks(
            task(1, status="In Progress"),
            task(2, deps=["RV-1"]),
            task(3, priority="low"),
            task(4, priority="high"),
        )
        self.assertEqual([t["id"] for t in board.ready(b)], ["RV-4", "RV-3"])

    def test_ready_filters_by_lane(self):
        b = tasks(task(1, labels=["lane-core"]), task(2, labels=["lane-docs"]))
        self.assertEqual([t["id"] for t in board.ready(b, "docs")], ["RV-2"])

    def test_decisions_lists_open_tasks_waiting_on_the_human(self):
        b = tasks(
            task(1, labels=["needs-decision"]),
            task(2, status="Done", labels=["needs-decision"]),
            task(3),
        )
        self.assertEqual([t["id"] for t in board.decisions(b)], ["RV-1"])

    def test_ready_hints_at_a_possible_fork_gate_with_open_decision_ids(self):
        b = tasks(
            task(12, status="In Progress", labels=["needs-decision", "lane-docs"]),
            task(2, labels=["needs-decision"]),
            task(3, status="Done", labels=["needs-decision"]),
            {**task(4, labels=["needs-decision"]), "archived": True},
            task(5, labels=["lane-core"]),
        )
        out = io.StringIO()
        with (
            patch.object(board, "snapshot", return_value=(b, {"m-1"}, [])),
            contextlib.redirect_stdout(out),
        ):
            result = board.main(["--lane", "core"], Path("."))
        self.assertEqual(result, 0)
        hints = [line for line in out.getvalue().splitlines() if "possible fork gate" in line]
        self.assertEqual(hints, ["possible fork gate (needs-decision): RV-2, RV-12"])
        self.assertIn("1 ready, 1 in progress, 1/4 done", out.getvalue())

    def test_ready_has_no_fork_gate_hint_without_open_decisions(self):
        b = tasks(
            task(1),
            task(2, status="Done", labels=["needs-decision"]),
            {**task(3, labels=["needs-decision"]), "archived": True},
        )
        out = io.StringIO()
        with (
            patch.object(board, "snapshot", return_value=(b, {"m-1"}, [])),
            contextlib.redirect_stdout(out),
        ):
            self.assertEqual(board.main([], Path(".")), 0)
        self.assertNotIn("fork gate", out.getvalue())

    def test_debt_counts_done_tasks_with_the_label_only(self):
        b = tasks(
            task(1, status="Done", labels=["review-debt"]),
            task(2, status="In Progress", labels=["review-debt"]),
            task(3, status="Done"),
            task(4, status="Done", labels=["playtest-debt"]),
        )
        self.assertEqual([t["id"] for t in board.debt(b)], ["RV-1"])
        self.assertEqual([t["id"] for t in board.debt(b, "playtest-debt")], ["RV-4"])

    def test_a_gate_is_due_at_the_threshold(self):
        two = tasks(*(task(n, status="Done", labels=["review-debt"]) for n in (1, 2)))
        three = tasks(*(task(n, status="Done", labels=["review-debt"]) for n in (1, 2, 3)))
        self.assertFalse(board.gate_due(two))
        self.assertTrue(board.gate_due(three))
        self.assertTrue(board.gate_due(two, threshold=2))

    def test_roadmap_id_is_read_from_the_title_even_when_folded(self):
        self.assertEqual(board.roadmap_id("[EN-063] Board hygiene"), "EN-063")
        self.assertEqual(board.roadmap_id("[EN-063] Board hygiene: more\n words"), "EN-063")
        self.assertIsNone(board.roadmap_id("No id here"))

    def test_duplicate_roadmap_ids_name_every_task_that_shares_one(self):
        b = tasks(
            titled(1, "[AR-010] one", status="Done"),
            titled(2, "[AR-010] two"),
            titled(3, "[AR-011] three"),
        )
        self.assertEqual(board.duplicate_roadmap_ids(b), {"AR-010": ["RV-1", "RV-2"]})

    def test_unique_roadmap_ids_are_not_reported(self):
        b = tasks(titled(1, "[AR-010] one"), titled(2, "[AR-011] two"))
        self.assertEqual(board.duplicate_roadmap_ids(b), {})

    def test_open_tasks_without_criteria_are_listed_but_done_ones_are_not(self):
        b = tasks(
            titled(1, "[A-1] x", criteria=False),
            titled(2, "[A-2] x", status="In Progress", criteria=False),
            titled(3, "[A-3] x", status="Done", criteria=False),
            titled(4, "[A-4] x"),
        )
        self.assertEqual([t["id"] for t in board.missing_criteria(b)], ["RV-1", "RV-2"])

    def test_problems_report_each_kind(self):
        b = tasks(titled(1, "[A-1] x"), titled(2, "[A-1] y", criteria=False))
        self.assertEqual(len(board.problems(b)), 2)
        self.assertEqual(board.problems(tasks(titled(1, "[A-1] x"))), [])

    def test_archived_tasks_count_only_for_duplicate_ids(self):
        archived = {**titled(2, "[A-1] old", criteria=False), "archived": True}
        b = tasks(titled(1, "[A-1] x"), archived)
        self.assertEqual([t["id"] for t in board.ready(b)], ["RV-1"])
        self.assertEqual(board.missing_criteria(b), [])
        self.assertEqual(board.duplicate_roadmap_ids(b), {"A-1": ["RV-1", "RV-2"]})

    def test_every_task_needs_a_milestone_that_exists_archived_ones_excepted(self):
        bare = {**titled(1, "[A-1] x", status="Done"), "milestone": None}
        stray = {**titled(2, "[A-2] x"), "milestone": "m-99"}
        archived = {**titled(3, "[A-3] x"), "milestone": None, "archived": True}
        b = tasks(bare, stray, archived, titled(4, "[A-4] x"))
        self.assertEqual(
            board.problems(b, {"m-1"}),
            ["RV-1 has no milestone", "RV-2 has unknown milestone m-99"],
        )
        self.assertEqual(board.problems(b), ["RV-1 has no milestone"])

    def test_ready_reports_debt_with_the_configured_label_and_threshold(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "backlog/tasks").mkdir(parents=True)
            (root / "backlog/milestones").mkdir()
            (root / "backlog/milestones/m-1 - one.md").write_text("---\nid: m-1\n---\n")
            for n in (1, 2):
                (root / f"backlog/tasks/rv-{n} - t.md").write_text(
                    f"---\nid: RV-{n}\ntitle: '[X-{n}] t'\nstatus: Done\nmilestone: m-1\n"
                    "labels:\n  - feel-debt\n---\n"
                )

            def run(threshold):
                out = io.StringIO()
                with contextlib.redirect_stdout(out):
                    board.main([], root, "feel-debt", threshold)
                return out.getvalue()

            self.assertIn("feel-debt 2 (gate at 3): RV-1, RV-2", run(3))
            self.assertIn("feel-debt 2 (HUMAN GATE DUE): RV-1, RV-2", run(2))

    def test_the_ravdo_board_has_no_problems(self):
        root = support.REPO
        self.assertEqual(board.problems(board.load(root), board.milestones(root)), [])


if __name__ == "__main__":
    unittest.main()
