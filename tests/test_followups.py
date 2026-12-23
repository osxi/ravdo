import contextlib
import io
import os
import shutil
import unittest
from unittest import mock

import support
from ravdo import board, board_backend, brief, config, followups
from test_board_backend import FAKE_CLI, REFERENCE, project

GOOD = (
    "- [PRC-900] First step | criterion: One command works | milestone: m-1"
    " | why: user | labels: P3, size-S"
)
GOOD2 = (
    "- [PRC-901] Second step | criterion: Docs say so | criterion: Test covers it"
    " | milestone: m-1 | why: security"
)


def handoff(follow_ups: str) -> str:
    return f"# AB-7: Slice\n\n## Follow-ups\n{follow_ups}\n\n## CIR draft\nbody\n\n## Commit\nabc\n"


def initialized(path) -> None:
    """A project on the reference backend with its board made: `init` starts the backend twice."""
    shutil.copytree(project(f'[board]\nbackend = "{REFERENCE}"\n'), path)
    board_backend.resolve(config.load(path)).call("init", payload={"name": "demo", "prefix": "AB"})


class FollowupsTest(unittest.TestCase):
    def setUp(self):
        self.root = support.mkdtemp() / "project"
        shutil.copytree(support.template(("board",), initialized), self.root)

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

    def test_an_item_without_why_user_or_security_files_nothing(self):
        for field, word in (
            ("", "missing why"),
            (" | why: tidiness", "unknown why tidiness"),
            (" | why: user|security", "unknown why user|security"),
        ):
            with self.subTest(field=field):
                line = f"- [PRC-906] Edge case | criterion: c | milestone: m-1{field}"
                rc, _, err = self.run_cmd(handoff(line))
                self.assertEqual(rc, 1)
                self.assertIn(word, err)
                self.assertIn("Known limitations", err)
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

    def test_a_filed_follow_up_names_the_handoffs_task_in_its_description(self):
        self.assertEqual(self.run_cmd(handoff(GOOD))[0], 0)
        (made,) = self.tasks().values()
        self.assertEqual(made["body"], "Follow-up from AB-7.")

    def test_type_defaults_to_feature_and_a_type_field_sets_it(self):
        # The reference backend drops `type` (it is not in the task shape): check the payload.
        text = handoff(f"{GOOD}\n{GOOD2} | type: Bug")
        backend = mock.Mock()
        backend.has.return_value = False
        backend.call.return_value = {"task": {"id": "AB-1", "title": "t"}}
        with (
            mock.patch.object(board, "load", return_value={}),
            mock.patch.object(board, "milestones", return_value={"m-1"}),
            mock.patch.object(board_backend, "for_root", return_value=backend),
        ):
            self.assertEqual(self.run_cmd(text)[0], 0)
        sent = [c.kwargs["payload"] for c in backend.call.call_args_list]
        self.assertEqual([p["type"] for p in sent], ["feature", "bug"])

    def test_dry_run_shows_each_type(self):
        _, out, _ = self.run_cmd(handoff(f"{GOOD}\n{GOOD2} | type: docs"), "--dry-run")
        self.assertIn("[PRC-900] First step (m-1, feature)", out)
        self.assertIn("[PRC-901] Second step (m-1, docs)", out)

    def test_an_unconfigured_type_files_nothing(self):
        rc, _, err = self.run_cmd(handoff(f"{GOOD}\n{GOOD2} | type: story"))
        self.assertEqual(rc, 1)
        self.assertIn("unknown type story", err)
        self.assertEqual(self.tasks(), {})

    def test_configured_types_replace_the_documented_list_before_any_creation(self):
        self.root = project()
        with mock.patch.dict(os.environ, FAKE_CLI):
            board_backend.for_root(self.root).call("init", payload={"prefix": "AB"})
            path = self.root / "backlog/config.yml"
            text = path.read_text()
            path.write_text(
                text.replace(
                    'types: ["feature", "bug", "chore", "spike", "docs", "human"]',
                    'types: ["feature", "story"]',
                )
            )
            for flags in ((), ("--dry-run",)):
                with self.subTest(flags=flags):
                    rc, _, err = self.run_cmd(handoff(f"{GOOD}\n{GOOD2} | type: bug"), *flags)
                    self.assertEqual(rc, 1)
                    self.assertIn("unknown type bug", err)
                    self.assertIn("feature, story", err)
                    self.assertEqual(self.tasks(), {})
            rc, _, err = self.run_cmd(handoff(f"{GOOD2} | type: story"))
            self.assertEqual((rc, err), (0, ""))
            (made,) = (self.root / "backlog/tasks").glob("*.md")
            self.assertIn("type: story", made.read_text())
            path.write_text(path.read_text().replace('types: ["feature", "story"]', "types: []"))
            rc, _, err = self.run_cmd(handoff(GOOD))
            self.assertEqual(rc, 1)
            self.assertIn("unknown type feature", err)
            self.assertEqual(len(self.tasks()), 1)

    def test_advertised_types_failure_or_malformed_list_files_nothing(self):
        for reply in (board_backend.BackendError("types unavailable"), {"types": [1]}):
            with self.subTest(reply=reply):
                backend = mock.Mock()
                backend.has.return_value = True
                if isinstance(reply, Exception):
                    backend.call.side_effect = reply
                else:
                    backend.call.return_value = reply
                with (
                    mock.patch.object(board_backend, "for_root", return_value=backend),
                    mock.patch.object(board, "load", return_value={}),
                ):
                    rc, _, err = self.run_cmd(handoff(GOOD))
                self.assertEqual(rc, 1)
                self.assertIn("nothing filed", err)
                backend.call.assert_called_once_with("types")
                self.assertEqual(self.tasks(), {})

    def test_a_handoff_whose_heading_names_no_task_files_nothing(self):
        for head in ("# Notes", "# [PRC-900] First step", "no heading"):
            with self.subTest(head=head):
                text = f"{head}\n\n## Follow-ups\n{GOOD}\n\n## Verification\n# AB-7: no\n"
                rc, _, err = self.run_cmd(text)
                self.assertEqual(rc, 1)
                self.assertIn("# <task-id>: <title>", err)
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
