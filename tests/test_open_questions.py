"""Open questions: parsed from the task body, shown by ready, and a bar to launching."""

import contextlib
import io
import unittest
from unittest.mock import patch

import support  # noqa: F401
from ravdo import board, open_questions

BODY = """## Objective
Do a thing.

## Open questions
- [ ] Which provider runs this?
- [x] Which size? — M
- [~] Rename the flag? — deferred: after the wave

## Decisions
- [ ] not a question
"""


class ParseTest(unittest.TestCase):
    def test_states_are_read_from_the_section_only(self):
        found = open_questions.parse(BODY)
        self.assertEqual(
            [(q["state"], q["text"]) for q in found],
            [
                ("open", "Which provider runs this?"),
                ("answered", "Which size? — M"),
                ("deferred", "Rename the flag? — deferred: after the wave"),
            ],
        )
        self.assertEqual([q["text"] for q in open_questions.unanswered(BODY)], [found[0]["text"]])

    def test_no_section_or_none_means_no_questions(self):
        self.assertEqual(open_questions.unanswered("## Objective\nx\n"), [])
        self.assertEqual(open_questions.unanswered("## Open questions\nnone\n"), [])
        self.assertEqual(open_questions.unanswered(None), [])


class ReadyTest(unittest.TestCase):
    def test_ready_lists_unanswered_questions_under_the_task(self):
        t = {
            "id": "RV-1",
            "title": "t1",
            "status": "To Do",
            "priority": "medium",
            "labels": [],
            "dependencies": [],
            "milestone": "m-1",
            "criteria": True,
            "body": BODY,
            "archived": False,
        }
        out = io.StringIO()
        with (
            patch.object(board, "snapshot", return_value=({"RV-1": t}, {"m-1"}, [])),
            patch.object(board.records, "proposed", return_value=[]),
            patch.object(board.backlog_browser, "warning", return_value=None),
            contextlib.redirect_stdout(out),
        ):
            board.main([], support.REPO)
        text = out.getvalue()
        self.assertIn("open question: Which provider runs this?", text)
        self.assertNotIn("Which size", text)
        self.assertIn("1 with open questions", text)
        self.assertEqual(board.brief_line(t), "RV-1  t1  -  [1 open question]")


if __name__ == "__main__":
    unittest.main()
