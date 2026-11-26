import contextlib
import io
import unittest

import support  # noqa: F401
from ravdo import board, board_backend, brief, config, followups
from test_board_backend import REFERENCE, project

GOOD = "- [PRC-900] First step | criterion: One command works | milestone: m-1 | labels: P3, size-S"
GOOD2 = (
    "- [PRC-901] Second step | criterion: Docs say so | criterion: Test covers it | milestone: m-1"
)


def handoff(follow_ups: str) -> str:
    return f"# T\n\n## Follow-ups\n{follow_ups}\n\n## CIR draft\nbody\n\n## Commit\nabc\n"


class FollowupsTest(unittest.TestCase):
    def setUp(self):
        self.root = project(f'[board]\nbackend = "{REFERENCE}"\n')
        board_backend.resolve(config.load(self.root)).call(
            "init", payload={"name": "demo", "prefix": "AB"}
        )

    def run_cmd(self, text: str, *flags: str) -> tuple[int, str, str]:
        path = self.root / "h.md"
        path.write_text(text)
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            rc = followups.main([str(path), *flags], self.root)
        return rc, out.getvalue(), err.getvalue()

    def tasks(self) -> dict:
        return board.load(self.root)

    def test_files_each_item_with_criteria_milestone_and_labels(self):
        rc, out, err = self.run_cmd(handoff(f"{GOOD}\n{GOOD2}"))
        self.assertEqual((rc, err), (0, ""))
        made = {t["title"]: t for t in self.tasks().values()}
        first = made["[PRC-900] First step"]
        self.assertEqual(first["milestone"], "m-1")
        self.assertEqual(first["criteria"], [{"text": "One command works", "done": False}])
        self.assertIn("size-S", first["labels"])
        self.assertEqual(len(made["[PRC-901] Second step"]["criteria"]), 2)
        self.assertIn("PRC-900", out)

    def test_an_item_without_criterion_or_milestone_files_nothing(self):
        text = handoff(
            f"{GOOD}\n- [PRC-902] No criterion | milestone: m-1\n- [PRC-903] No ms | criterion: c"
        )
        rc, out, err = self.run_cmd(text)
        self.assertEqual(rc, 1)
        self.assertIn("PRC-902", err)
        self.assertIn("criterion", err)
        self.assertIn("PRC-903", err)
        self.assertIn("milestone", err)
        self.assertEqual(self.tasks(), {})

    def test_item_without_roadmap_id_unknown_milestone_or_key_is_refused(self):
        for line, word in (
            ("- No id | criterion: c | milestone: m-1", "roadmap id"),
            ("- [PRC-904] T | criterion: c | milestone: m-99", "m-99"),
            ("- [PRC-905] T | criterion: c | milestone: m-1 | color: red", "color"),
        ):
            with self.subTest(line=line):
                rc, _, err = self.run_cmd(handoff(line))
                self.assertEqual(rc, 1)
                self.assertIn(word, err)
        self.assertEqual(self.tasks(), {})

    def test_dry_run_files_nothing_and_a_rerun_refuses_duplicates(self):
        rc, out, _ = self.run_cmd(handoff(GOOD), "--dry-run")
        self.assertEqual(rc, 0)
        self.assertIn("PRC-900", out)
        self.assertEqual(self.tasks(), {})
        self.assertEqual(self.run_cmd(handoff(GOOD))[0], 0)
        rc, _, err = self.run_cmd(handoff(GOOD))
        self.assertEqual(rc, 1)
        self.assertIn("already used", err)
        self.assertEqual(len(self.tasks()), 1)

    def test_none_files_nothing_and_missing_section_or_prose_is_reported(self):
        self.assertEqual(self.run_cmd(handoff("None."))[0], 0)
        self.assertEqual(self.run_cmd("# T\n## Commit\nabc\n")[0], 1)
        rc, _, err = self.run_cmd(handoff("Someone should look at X."))
        self.assertEqual(rc, 1)
        self.assertIn("no follow-up items", err)
        self.assertEqual(self.tasks(), {})

    def test_template_follow_ups_example_is_accepted_by_dry_run_rules(self):
        template = support.REPO / "framework" / "templates" / "handoff.md"
        # The skeleton sits in a ```markdown fence; drop the fence lines to read it as a handoff.
        lines = template.read_text(encoding="utf-8").splitlines()
        skeleton = "\n".join(ln for ln in lines if not ln.lstrip().startswith("```"))
        section = brief.handoff_section(skeleton, "Follow-ups")
        items = followups.parse(section or "")
        self.assertEqual(len(items), 1, "the template needs one bullet example")
        self.assertEqual(followups.problems(items, {"m-4"}, set()), [])

    def test_usage_and_unreadable_file(self):
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            self.assertEqual(followups.main([], self.root), 2)
            self.assertEqual(followups.main(["/nonexistent/h.md"], self.root), 1)
