"""`ravdo resume` names the close-out steps still owed (throwaway git repo, fake board)."""

import json
import subprocess
import unittest
from pathlib import Path
from unittest.mock import patch

import support  # noqa: F401
from ravdo import board_backend, config, resume, worker_state

FOLLOW_UP = "- [CORE-9] New thing | criterion: it works | milestone: m-1 | why: user\n"


def git(root: Path, *args: str) -> str:
    done = subprocess.run(
        ["git", "-C", str(root), *args], check=True, capture_output=True, text=True
    )
    return done.stdout.strip()


def task(n: int, status: str = "In Progress", title: str = "", body: str = "", **more) -> dict:
    return {
        "id": f"RV-{n}",
        "title": title or f"[EN-{n}] t{n}",
        "status": status,
        "labels": [],
        "body": body,
        "archived": False,
        **more,
    }


def handoff(n: int, follow_ups: str = "None.\n", end: str = "HANDOFF COMPLETE\n") -> str:
    return f"# RV-{n}: x\n\n## Follow-ups\n{follow_ups}\n## Commit\nabc\n\n{end}"


class OwedTest(unittest.TestCase):
    def setUp(self):
        self.root = (support.mkdtemp() / "main").resolve()
        self.root.mkdir()
        (self.root / "ravdo.toml").write_text('[project]\nprefix = "RV"\n', encoding="utf-8")
        (self.root / ".gitignore").write_text("reports/\ntelemetry/\n", encoding="utf-8")
        git(self.root, "init", "-q", "-b", "main")
        git(self.root, "config", "user.email", "nobody")
        git(self.root, "config", "user.name", "t")
        git(self.root, "add", ".")
        git(self.root, "commit", "-q", "-m", "start")
        self.cfg = config.load(self.root)
        self.tasks: dict[str, dict] = {}
        self.drafts: dict[str, dict] = {}
        for name, fake in (
            ("snapshot", lambda cfg: (self.tasks, set(), [])),
            ("load", lambda cfg, include_drafts=False: {**self.tasks, **self.drafts}),
        ):
            patcher = patch.object(resume.board, name, side_effect=fake)
            patcher.start()
            self.addCleanup(patcher.stop)

    def board(self, *tasks: dict) -> None:
        self.tasks = {t["id"]: t for t in tasks}

    def tree(self, n: int, commits: int = 1) -> Path:
        """A worker's worktree on its branch, with that many commits."""
        path = self.root.parent / f"wt-{n}"
        git(self.root, "worktree", "add", "-q", "-b", f"feat/rv-{n}-slug", str(path), "main")
        for i in range(commits):
            git(path, "commit", "-q", "--allow-empty", "-m", f"work {i}")
        return path

    def merge(self, n: int, message: str = "") -> str:
        args = ["-m", message] if message else ["--no-edit"]
        git(self.root, "merge", "-q", "--no-ff", *args, f"feat/rv-{n}-slug")
        return git(self.root, "rev-parse", "HEAD")

    def remove(self, n: int) -> None:
        git(self.root, "worktree", "remove", "--force", str(self.root.parent / f"wt-{n}"))

    def report(self, base: Path, n: int, text: str) -> None:
        path = base / "reports" / f"rv-{n}-handoff.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def owed(self) -> list[tuple[str, str, str]]:
        return [(o["kind"], o["task"], o["command"]) for o in resume.collect(self.cfg)["owed"]]

    DONE = "{c} backlog task edit RV-{n} -s Done && {c} worker commit RV-{n}"

    def done(self, n: int) -> tuple[str, str, str]:
        return ("merged", f"RV-{n}", self.DONE.format(c=self.cfg.cli, n=n))

    def finish(self, kind: str, n: int) -> tuple[str, str, str]:
        return (kind, f"RV-{n}", f"{self.cfg.cli} worker finish RV-{n}")

    def test_a_merged_task_that_is_not_done(self):
        self.board(task(1), task(2, "Done"), task(3, "To Do", archived=True), task(11))
        for n in (1, 2, 3):
            self.tree(n)
            self.merge(n)
            self.remove(n)
        self.assertEqual(self.owed(), [self.done(1)])

    def test_a_merge_whose_worktree_is_still_there_is_finished(self):
        self.board(task(1))
        self.tree(1)
        self.merge(1)
        self.assertEqual(self.owed(), [self.finish("merged", 1)])

    def test_a_merge_without_the_task_id_is_found_in_telemetry_or_the_task(self):
        for n in (1, 2):
            self.tree(n)
        first, second = (self.merge(n, "Merge finished work") for n in (1, 2))
        for n in (1, 2):
            self.remove(n)
        self.board(task(1), task(2, body=f"Shipped in code commit {second}."), task(3))
        record = {"id": "RV-1:merged", "task": "RV-1", "signal": "merged", "value": first}
        (self.root / "telemetry").mkdir(exist_ok=True)
        (self.root / "telemetry/outcomes.jsonl").write_text(
            json.dumps(record) + "\n", encoding="utf-8"
        )
        self.assertEqual(self.owed(), [self.done(1), self.done(2)])

    def test_a_fresh_worker_is_not_merged(self):
        self.board(task(1))
        self.tree(1, commits=0)
        self.assertEqual(self.owed(), [])

    def test_a_second_slice_in_flight_hides_the_first_merge(self):
        for commits in (0, 1):
            with self.subTest(commits=commits):
                n = 1 + commits
                self.board(task(n))
                self.tree(n)
                self.merge(n)
                self.remove(n)
                git(self.root, "branch", "-D", f"feat/rv-{n}-slug")
                self.tree(n, commits=commits)
                self.assertEqual(self.owed(), [])

    def test_a_launched_worker_whose_task_is_unclaimed(self):
        self.board(task(1, "To Do"), task(2, "To Do"), task(3), task(4, "To Do"))
        for n in (1, 2, 3):
            self.tree(n, commits=0)
        # A sandboxed worker is on a detached HEAD: only launch's record names its branch.
        wt = self.root.parent / "wt-2"
        git(wt, "checkout", "-q", "--detach")
        for n, where in ((2, wt), (4, self.root.parent / "gone")):
            record = {"task": f"RV-{n}", "branch": f"feat/rv-{n}-slug", "tip": "x"}
            worker_state.save(self.root, {**record, "worktree": str(where)})
        claim = '{c} backlog task edit RV-{n} -s "In Progress" -a @rv{n}'
        self.assertEqual(
            self.owed(),
            [("unclaimed", f"RV-{n}", claim.format(c=self.cfg.cli, n=n)) for n in (1, 2)],
        )

    def test_a_complete_handoff_that_is_not_merged(self):
        self.board(task(1), task(2), task(3, "Done"))
        for n, end in ((1, "HANDOFF COMPLETE\n"), (2, "still going\n"), (3, "HANDOFF COMPLETE\n")):
            self.report(self.tree(n), n, handoff(n, end=end))
        self.assertEqual(self.owed(), [self.finish("handoff", 1)])

    def follow_ups(self) -> list[str]:
        return [o["reason"] for o in resume.collect(self.cfg)["owed"] if o["kind"] == "follow-ups"]

    def test_follow_ups_that_are_not_filed(self):
        self.board(task(1))
        self.report(self.root, 1, handoff(1, FOLLOW_UP))
        command = f"{self.cfg.cli} followups reports/rv-1-handoff.md"
        self.assertEqual(self.owed(), [("follow-ups", "RV-1", command)])
        self.assertEqual(self.follow_ups(), ["follow-ups not filed: [CORE-9]"])

    def test_follow_ups_come_before_the_command_that_marks_the_task_done(self):
        self.board(task(1))
        self.tree(1)
        self.merge(1)
        self.remove(1)
        self.report(self.root, 1, handoff(1, FOLLOW_UP))
        steps = resume.collect(self.cfg)["owed"]
        self.assertEqual([s["kind"] for s in steps], ["follow-ups", "merged"])
        self.assertIn("first: criteria, Definition of Done, Final Summary", steps[1]["reason"])

    def test_an_unclaimed_worker_may_never_have_started(self):
        self.board(task(1, "To Do"))
        self.tree(1, commits=0)
        self.assertIn("worker resume", resume.collect(self.cfg)["owed"][0]["reason"])

    def test_filed_follow_ups_are_not_owed(self):
        self.report(self.root, 1, handoff(1, FOLLOW_UP))
        for filed in (
            task(5, "To Do", "[CORE-9] New thing"),
            task(5, "To Do", "[CORE-12] new thing"),
            task(5, "Done", "[CORE-9] Better title", body="Follow-up from RV-1."),
            task(5, "To Do", "[CORE-9] New thing", archived=True),
        ):
            with self.subTest(title=filed["title"]):
                self.board(task(1), filed)
                self.assertEqual(self.owed(), [])
        self.board(task(1))
        self.drafts = {"RV-6": task(6, "To Do", "[CORE-9] New thing", draft=True)}
        self.assertEqual(self.owed(), [])

    def test_another_task_with_the_same_roadmap_id_does_not_count_as_filed(self):
        self.board(task(1), task(5, "To Do", "[CORE-9] Unrelated", body="Follow-up from RV-12."))
        self.report(self.root, 1, handoff(1, FOLLOW_UP))
        self.assertEqual(len(self.follow_ups()), 1)

    def test_a_partly_filed_handoff_says_what_the_command_needs(self):
        self.board(task(1), task(5, "To Do", "[CORE-9] New thing"))
        self.report(self.root, 1, handoff(1, FOLLOW_UP + FOLLOW_UP.replace("CORE-9", "CORE-10")
                                          .replace("New", "Other")))  # fmt: skip
        reason = "follow-ups not filed: [CORE-10] (first delete the filed bullets there)"
        self.assertEqual(self.follow_ups(), [reason])

    def test_no_follow_ups_in_any_spelling(self):
        self.board(task(1))
        for text in ("None.\n", "- None.\n", "- None: nothing found\n", "- n/a\n", ""):
            with self.subTest(text=text):
                self.report(self.root, 1, handoff(1, text))
                self.assertEqual(self.owed(), [])

    def test_old_handoffs_of_closed_tasks_owe_nothing(self):
        self.board(*(task(n, "Done") for n in range(1, 201)))
        for n in range(1, 203):  # two of them are not on the board at all
            self.report(self.root, n, handoff(n, FOLLOW_UP))
        data = resume.collect(self.cfg)
        self.assertEqual(data["owed"], [])
        self.assertIn("Owed: nothing", resume.render(data).splitlines())

    def test_it_reads_the_same_from_a_worktree(self):
        self.board(task(1), task(2))
        self.tree(1)
        self.merge(1)
        self.remove(1)
        wt = self.tree(2)
        self.report(wt, 2, handoff(2))
        self.cfg = config.load(wt)
        self.assertEqual(self.owed(), [self.finish("handoff", 2), self.done(1)])

    def test_what_cannot_be_read_is_unknown_and_not_nothing(self):
        down = board_backend.BackendError("down")
        with patch.object(resume.board, "snapshot", side_effect=down):
            data = resume.collect(self.cfg)
        self.assertIsNone(data["owed"])
        self.assertIn("Owed: unknown (down)", resume.render(data))
        (self.root / "ravdo.toml").write_text(
            '[project]\nprefix = "RV"\n[policy]\nbase_branch = "gone"\n', encoding="utf-8"
        )
        data = resume.collect(config.load(self.root))
        self.assertIsNone(data["owed"])
        self.assertIn("Owed: unknown (", resume.render(data))

    def test_text_and_json_carry_the_same_steps_and_commands_are_whole(self):
        self.board(task(1))
        deep = self.root.parent / ("long-" * 30)
        git(self.root, "worktree", "add", "-q", "-b", "feat/rv-1-slug", str(deep), "main")
        self.report(deep, 1, handoff(1, FOLLOW_UP))
        data = resume.collect(self.cfg)
        text = resume.render(data)
        self.assertEqual([o["kind"] for o in data["owed"]], ["handoff", "follow-ups"])
        for step in data["owed"]:
            self.assertIn(f"  {step['task']} {step['reason']}: {step['command']}\n", text)
        self.assertIn(str(deep), data["owed"][1]["command"])

    def test_every_section_full_keeps_the_last_lines(self):
        notes = "<!-- SECTION:NOTES:BEGIN -->\nnote\n<!-- SECTION:NOTES:END -->\n"
        self.board(
            *(task(n, body=notes) for n in range(1, 10)),
            task(50, "To Do", labels=["needs-decision"]),
        )
        for n in range(1, 10):
            self.tree(n)
            self.report(self.root, n, handoff(n, FOLLOW_UP))
        for i in range(5):
            git(self.root, "commit", "-q", "--allow-empty", "-m", f"c{i}")
        data = resume.collect(self.cfg)
        lines = resume.render(data).splitlines()
        self.assertEqual(len(lines), resume.MAX_LINES)
        self.assertIn("waiting on the human: RV-50", lines[-1])
        self.assertEqual(data["more"]["owed"], 3)


if __name__ == "__main__":
    unittest.main()
