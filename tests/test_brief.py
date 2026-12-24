"""Brief views: `ravdo handoff <file>`, `ready --brief` and `tasks --brief`."""

import contextlib
import io
import unittest
from pathlib import Path
from unittest.mock import patch

import support  # noqa: F401
from ravdo import board, brief

HANDOFF = """# RV-1: slice

## Changes (files)
- a.py: new

## Verification
RED seen. Ran `check --jobs 4`.
All checks passed.

## Not verified
None.

## Deviations
None.

## Follow-ups
RV-9: more. Acceptance: it works.

## CDR candidates
None.

## Commit
abc

HANDOFF COMPLETE
"""


def task(n, status="To Do", labels=(), **extra):
    return {
        "id": f"RV-{n}",
        "title": f"[X-{n}] title {n}",
        "status": status,
        "labels": list(labels),
        "dependencies": [],
        "archived": False,
        "criteria": [1],
        "milestone": "m-1",
        **extra,
    }


def run(fn, *args):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        rc = fn(*args)
    return rc, out.getvalue(), err.getvalue()


class HandoffTest(unittest.TestCase):
    def digest(self, text):
        path = support.mkdtemp() / "h.md"
        path.write_text(text, encoding="utf-8")
        return run(brief.handoff_main, [str(path)])

    def test_prints_five_sections_and_check_line(self):
        rc, out, err = self.digest(HANDOFF)
        self.assertEqual(rc, 0)
        for heading in ("Changes (files)", "Not verified", "Deviations", "Follow-ups"):
            self.assertIn(heading, out)
        self.assertIn("All checks passed.", out)
        self.assertNotIn("CDR candidates", out)
        self.assertEqual(err, "")

    def test_a_check_line_that_names_skipped_jobs_is_the_check_line(self):
        line = "Checks passed; not configured: lint. (3s)"
        text = HANDOFF.replace("RED seen.", "RED: 2 tests failed.")
        rc, out, _ = self.digest(text.replace("All checks passed.", line))
        self.assertEqual(rc, 0)
        self.assertIn(f"Check: {line}\n", out)

    def test_missing_marker_warns(self):
        rc, out, err = self.digest(HANDOFF.replace("HANDOFF COMPLETE\n", ""))
        self.assertEqual(rc, 1)
        self.assertIn("missing HANDOFF COMPLETE", err)

    def test_marker_not_final_warns(self):
        rc, out, err = self.digest(HANDOFF + "\nReview fixes\n")
        self.assertEqual(rc, 1)
        self.assertIn("not the last line", err)

    def test_malformed_sections_are_flagged_not_fatal(self):
        rc, out, err = self.digest("just text\n")
        self.assertEqual(rc, 1)
        self.assertIn("Changes (files): (missing section)", out)
        self.assertIn("missing HANDOFF COMPLETE", err)

    def test_empty_file_and_missing_file_and_usage(self):
        self.assertEqual(self.digest("")[0], 1)
        self.assertEqual(run(brief.handoff_main, ["/nonexistent/h.md"])[0], 1)
        self.assertEqual(run(brief.handoff_main, [])[0], 2)


class HandoffSectionTest(unittest.TestCase):
    def test_keeps_nested_headings_and_stops_at_template_headings(self):
        text = "## A\nx\n## CIR draft\none\n## Notes\ntwo\n## Commit\nabc\n"
        self.assertEqual(brief.handoff_section(text, "CIR draft"), "one\n## Notes\ntwo")
        self.assertEqual(brief.handoff_section(text, "Commit"), "abc")

    def test_absent_or_empty_is_none(self):
        self.assertIsNone(brief.handoff_section("## Commit\nabc\n", "CIR draft"))
        self.assertIsNone(brief.handoff_section("## CIR draft\n\n## Commit\nx\n", "CIR draft"))


class BriefListTest(unittest.TestCase):
    def setUp(self):
        self.tasks = {
            "RV-1": task(1, labels=["P1", "lane-core"]),
            "RV-2": task(2, "In Progress"),
            "RV-3": task(3, "Done"),
        }
        patcher = patch.object(board, "snapshot", return_value=(self.tasks, {"m-1"}, []))
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_ready_brief_one_line_per_task(self):
        rc, out, _ = run(board.main, ["--brief"], support.mkdtemp())
        self.assertEqual(rc, 0)
        self.assertEqual(out.splitlines(), ["RV-1  [X-1] title 1  P1,lane-core"])

    def test_tasks_brief_and_status_filter(self):
        rc, out, _ = run(brief.tasks_main, ["--brief"], Path("."))
        self.assertEqual(rc, 0)
        self.assertEqual(len(out.splitlines()), 3)
        _, out, _ = run(brief.tasks_main, ["--brief", "--status", "Done"], Path("."))
        self.assertEqual(out.splitlines(), ["RV-3  [X-3] title 3  -"])

    def test_tasks_without_brief_shows_status(self):
        _, out, _ = run(brief.tasks_main, [], Path("."))
        self.assertIn("In Progress", out)


if __name__ == "__main__":
    unittest.main()
