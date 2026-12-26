"""Task and roadmap ids that clash with a pushed task are renumbered (ADR-0012, points 6 and 7).

`renumber.run` on merged clones, for both boards that have the verb, and a branch from before a
renumbering. The same through `worker finish` is in test_worker_shared_ids.py.
"""

import json
import unittest
from pathlib import Path
from unittest.mock import patch

import support
from ravdo import (
    backlog_md,
    board_backend,
    board_conformance,
    config,
    record_links,
    records,
    renumber,
)
from test_renumber import INDEX, merge, replace

NOTES = "docs/notes.md"
SPACED = "First line.\n\n\n\nMiddle line.\n\n\n\nLast line.\n"
CLASHES = [("RV-2", "RV-3"), ("CORE-002", "CORE-003")]


def toml(backend: str) -> str:
    return f'[project]\nname = "x"\nprefix = "RV"\n[board]\nbackend = "{backend}"\n'


def backlog_task(number: int, title: str, deps: tuple = (), status: str = "To Do") -> str:
    listed = "dependencies:\n" + "".join(f"  - {d}\n" for d in deps) if deps else ""
    return (
        f"---\nid: RV-{number}\ntitle: '{title}'\nstatus: {status}\nlabels: []\n"
        f"{listed or 'dependencies: []' + chr(10)}milestone: m-1\n---\n\n"
        "## Acceptance Criteria\n<!-- AC:BEGIN -->\n- [ ] #1 It works\n<!-- AC:END -->\n"
    )


def flat_task(number: int, title: str, deps: tuple = (), status: str = "To Do") -> str:
    task = {
        "id": f"RV-{number}",
        "title": title,
        "status": status,
        "lane": None,
        "labels": [],
        "milestone": "m-1",
        "dependencies": list(deps),
        "priority": None,
        "size": None,
        "criteria": [{"text": "It works", "done": False}],
        "body": "",
        "archived": False,
        "draft": False,
    }
    return json.dumps(task, indent=2) + "\n"


def slug(title: str) -> str:
    return title.replace("[", "").replace("]", "").replace(" ", "-")


class Clones(unittest.TestCase):
    """Two clones of one project; `add` writes a task as the board would, without its CLI."""

    backend = "backlog-md"

    def setUp(self):
        at = support.mkdtemp()
        seed = at / "seed"
        seed.mkdir()
        (seed / "ravdo.toml").write_text(toml(self.backend))
        records.new("cdr", "Shared", seed)
        kept = ("ravdo.toml", INDEX, "docs/records/cdr/0001-shared.md")
        files = {rel: (seed / rel).read_text() for rel in kept} | {NOTES: SPACED}
        files[".gitignore"] = "\n".join(record_links.IGNORES) + "\n"
        path, text = self.task(1, "[CORE-001] Shared task")
        _remote, self.pushed, self.ours = support.two_clones(at / "clones", files | {path: text})

    def task(self, number: int, title: str, **facts) -> tuple[str, str]:
        return (
            f"backlog/tasks/rv-{number} - {slug(title)}.md",
            backlog_task(number, title, **facts),
        )

    def add(self, where: Path, number: int, title: str, **facts) -> str:
        rel, text = self.task(number, title, **facts)
        (where / rel).parent.mkdir(parents=True, exist_ok=True)
        (where / rel).write_text(text)
        return rel

    def commit(self, where: Path, message: str) -> str:
        support.git(where, "add", "-A")
        support.git(where, "commit", "-qm", message)
        return support.git(where, "rev-parse", "HEAD")

    def push(self) -> str:
        made = self.commit(self.pushed, "theirs")
        support.git(self.pushed, "push", "-q", "origin", "main")
        return made

    def run_it(self) -> renumber.Outcome:
        return renumber.run(config.load(self.ours), "origin/main")

    def tasks(self) -> dict[str, dict]:
        rows = board_backend.for_root(self.ours).call("list")["tasks"]
        self.assertEqual(len({t["id"] for t in rows}), len(rows), "two tasks share an id")
        return {t["id"]: t for t in rows}

    def read(self, rel: str) -> str:
        return (self.ours / rel).read_text()

    def assert_clean(self):
        self.assertEqual(support.git(self.ours, "status", "--porcelain"), "")


class BacklogTest(Clones):
    def test_the_unpushed_task_moves_and_the_pushed_one_is_byte_identical(self):
        theirs = self.add(self.pushed, 2, "[CORE-002] Theirs")
        self.push()
        self.add(self.ours, 2, "[CORE-002] Ours")
        self.commit(self.ours, "ours")
        merge(self.ours)
        done = self.run_it()
        self.assertEqual(done, renumber.Outcome(CLASHES, []))
        self.assertEqual((self.ours / theirs).read_bytes(), (self.pushed / theirs).read_bytes())
        rel, text = self.task(3, "[CORE-003] Ours")
        self.assertEqual(self.read(rel), text)
        self.assertEqual(set(self.tasks()), {"RV-1", "RV-2", "RV-3"})
        self.assertEqual(records.validate(self.ours), [])
        self.assert_clean()

    def test_unpushed_references_follow_and_pushed_ones_stay(self):
        self.add(self.pushed, 2, "[CORE-002] Theirs")
        blocked = self.add(self.pushed, 3, "[CORE-003] Blocked", deps=("RV-2",))
        replace(self.pushed, NOTES, "First line.", "By them: RV-2, CORE-002.")
        self.push()
        ours = self.add(self.ours, 2, "[CORE-002] Ours")
        waiting = self.add(self.ours, 7, "[CORE-007] Waiting", deps=("RV-1", "RV-2"))
        note = f"See RV-2, rv-2, CORE-002, RV-20, RV-2.1 and [it](../{ours})."
        replace(self.ours, NOTES, "Last line.", note)
        path = records.new("cdr", "Links", self.ours)
        path.write_text(path.read_text() + "RV-2\n")
        self.commit(self.ours, "ours")
        merge(self.ours)
        done = self.run_it()
        self.assertEqual(done, renumber.Outcome([("RV-2", "RV-8"), ("CORE-002", "CORE-008")], []))
        self.assertEqual(self.read(blocked), (self.pushed / blocked).read_text())
        self.assertEqual(self.tasks()["RV-7"]["dependencies"], ["RV-1", "RV-8"], waiting)
        self.assertIn("By them: RV-2, CORE-002.", self.read(NOTES))
        moved = self.task(8, "[CORE-008] Ours")[0]
        self.assertIn(
            f"See RV-8, rv-8, CORE-008, RV-20, RV-2.1 and [it](../{moved}).", self.read(NOTES)
        )
        self.assertTrue(path.read_text().endswith("RV-8\n"))
        self.assert_clean()

    @support.slow
    def test_only_the_roadmap_id_changes_when_only_that_clashes(self):
        self.add(self.pushed, 2, "[CORE-009] Theirs")
        self.push()
        self.add(self.ours, 4, "[CORE-009] Ours")
        self.commit(self.ours, "ours")
        merge(self.ours)
        self.assertEqual(self.run_it().changes, [("CORE-009", "CORE-010")])
        self.assertEqual(self.tasks()["RV-4"]["title"], "[CORE-010] Ours")
        self.assertEqual(self.tasks()["RV-2"]["title"], "[CORE-009] Theirs")
        self.assertTrue((self.ours / self.task(4, "[CORE-010] Ours")[0]).is_file())
        self.assert_clean()

    def test_records_and_tasks_are_one_commit(self):
        self.add(self.pushed, 2, "[CORE-002] Theirs")
        records.new("cdr", "Theirs", self.pushed)
        self.push()
        self.add(self.ours, 2, "[CORE-002] Ours")
        path = records.new("cdr", "Ours", self.ours)
        path.write_text(path.read_text() + "CDR-0002 is for RV-2.\n")
        self.commit(self.ours, "ours")
        merge(self.ours)
        before = support.git(self.ours, "rev-parse", "HEAD")
        done = self.run_it()
        self.assertEqual(done.changes, [("CDR-0002", "CDR-0003"), *CLASHES])
        self.assertEqual(support.git(self.ours, "rev-parse", "HEAD~1"), before)
        body = support.git(self.ours, "log", "-1", "--format=%b").splitlines()
        told = [line for line in body if line.startswith("Renumbered: ")]
        self.assertEqual(told, [f"Renumbered: {old} -> {new}" for old, new in done.changes])
        self.assertIn("CDR-0003 is for RV-3.\n", self.read("docs/records/cdr/0003-ours.md"))
        self.assert_clean()

    @support.slow
    def test_a_line_written_with_both_tasks_in_view_is_listed(self):
        self.add(self.pushed, 2, "[CORE-002] Theirs")
        self.push()
        self.add(self.ours, 2, "[CORE-002] Ours")
        self.commit(self.ours, "ours")
        merge(self.ours)
        replace(self.ours, NOTES, "Last line.", "After the merge: RV-2.")
        self.commit(self.ours, "later")
        done = self.run_it()
        self.assertEqual([r.text for r in done.unattributed], ["After the merge: RV-2."])
        self.assertIn("After the merge: RV-2.", self.read(NOTES))

    def assert_stopped(self, *words: str) -> None:
        before = support.git(self.ours, "rev-parse", "HEAD")
        with self.assertRaises(renumber.Stopped) as stopped:
            self.run_it()
        for word in words:
            self.assertIn(word, str(stopped.exception))
        self.assertEqual(support.git(self.ours, "rev-parse", "HEAD"), before)
        self.assert_clean()

    def clash(self, **facts) -> str:
        self.add(self.pushed, 2, "[CORE-002] Theirs")
        self.push()
        rel = self.add(self.ours, 2, "[CORE-002] Ours", **facts)
        self.commit(self.ours, "ours")
        merge(self.ours)
        return rel

    def test_a_task_with_a_worker_is_named_and_kept(self):
        rel = self.clash(status="In Progress")
        self.assert_stopped("RV-2", rel, "In Progress")

    @support.slow
    def test_a_board_without_the_verb_is_named(self):
        rel = self.clash()
        real = backlog_md.handle

        def without(cfg, verb, args, payload):
            rc, out = real(cfg, verb, args, payload)
            if verb == "capabilities":
                out["verbs"] = [v for v in out["verbs"] if v != "renumber"]
            return rc, out

        with patch.object(backlog_md, "handle", without):
            self.assert_stopped("backlog-md", "renumber", "RV-2", rel)

    @support.slow
    def test_tasks_without_a_path_cannot_be_told_apart(self):
        self.clash()
        real = backlog_md.handle

        def pathless(*args):
            rc, out = real(*args)
            out.pop("paths", None)
            return rc, out

        with patch.object(backlog_md, "handle", pathless):
            self.assert_stopped("RV-2", "path")

    @support.slow
    def test_a_subtask_id_is_left_to_a_person(self):
        self.add(self.pushed, 2, "[CORE-002] Theirs")
        self.push()
        rel = self.add(self.ours, 2, "[CORE-004] Ours")
        text = self.read(rel).replace("id: RV-2", "id: RV-1.1")
        (self.ours / rel).write_text(text)
        self.commit(self.ours, "ours")
        self.add(self.pushed, 5, "[CORE-005] Sub")
        sub = self.pushed / self.task(5, "[CORE-005] Sub")[0]
        sub.write_text(sub.read_text().replace("id: RV-5", "id: RV-1.1"))
        self.push()
        merge(self.ours)
        self.assert_stopped("RV-1.1", "by hand")


@support.slow
class LateBranchTest(Clones):
    """A branch that was forked before a renumbering and is merged after it."""

    def setUp(self):
        super().setUp()
        self.add(self.pushed, 2, "[CORE-002] Theirs")
        records.new("cdr", "Theirs", self.pushed)
        self.push()
        self.add(self.ours, 2, "[CORE-002] Ours")
        records.new("cdr", "Ours", self.ours)
        self.commit(self.ours, "ours")
        support.git(self.ours, "branch", "late")

    def renumber_and_push(self) -> None:
        merge(self.ours)
        self.run_it()
        support.git(self.ours, "push", "-q", "origin", "HEAD:main")
        support.git(self.ours, "fetch", "-q")

    def on_branch(self, branch: str, text: str, start: str = "") -> None:
        if start:
            support.git(self.ours, "branch", "--no-track", branch, start)
        support.git(self.ours, "checkout", "-q", branch)
        (self.ours / "docs" / f"{branch}.md").write_text(text)
        self.commit(self.ours, f"work on {branch}")
        support.git(self.ours, "checkout", "-q", "main")

    def merge_branch(self, branch: str) -> renumber.Outcome:
        support.git(self.ours, "merge", "-q", "--no-ff", "--no-edit", branch)
        return self.run_it()

    def test_its_own_lines_follow_the_renumbering(self):
        self.on_branch("late", "RV-2 CORE-002 CDR-0002 [r](records/cdr/0002-ours.md) RV-1\n")
        self.renumber_and_push()
        done = self.merge_branch("late")
        self.assertEqual(
            self.read("docs/late.md"),
            "RV-3 CORE-003 CDR-0003 [r](records/cdr/0003-ours.md) RV-1\n",
        )
        self.assertEqual(done.unattributed, [])
        self.assertEqual(set(done.changes), {("CDR-0002", "CDR-0003"), *CLASHES})
        body = support.git(self.ours, "log", "-1", "--format=%B")
        self.assertNotIn("Renumbered: ", body, "it renumbers no item")
        self.assert_clean()

    def test_a_branch_that_knew_only_the_pushed_task_is_left_alone(self):
        support.git(self.ours, "fetch", "-q")
        self.on_branch("knew", "RV-2\n", start="origin/main")
        self.renumber_and_push()
        self.assertEqual(self.merge_branch("knew"), renumber.Outcome([], []))
        self.assertEqual(self.read("docs/knew.md"), "RV-2\n")

    def test_a_branch_that_knew_neither_is_listed(self):
        self.on_branch("neither", "RV-2\n", start="main~1")
        self.renumber_and_push()
        done = self.merge_branch("neither")
        self.assertEqual(done.changes, [])
        self.assertEqual(
            [(r.path, r.text) for r in done.unattributed], [("docs/neither.md", "RV-2")]
        )
        self.assert_clean()

    def test_an_id_that_was_renumbered_twice_gets_the_newest(self):
        self.on_branch("late", "RV-2\n")
        merge(self.ours)
        self.run_it()
        self.add(self.pushed, 3, "[CORE-003] Theirs too")
        self.push()
        merge(self.ours)
        self.assertEqual(self.run_it().changes, [("RV-3", "RV-4"), ("CORE-003", "CORE-004")])
        self.merge_branch("late")
        self.assertEqual(self.read("docs/late.md"), "RV-4\n")

    def test_a_renumbering_of_another_task_is_not_followed(self):
        """RV-3 went to ours; a later RV-3 -> RV-4 of a third clone's task is another item."""
        self.on_branch("late", "RV-2\n")
        third = support.mkdtemp() / "c"
        support.git(
            self.ours.parent, "clone", "-q", str(self.ours.parent / "remote.git"), str(third)
        )
        support.git(third, "config", "user.name", "third")
        support.git(third, "config", "user.email", "c@example.invalid")  # privacy-ok
        self.add(third, 3, "[CORE-007] Third")
        self.commit(third, "third")
        self.renumber_and_push()
        merge(third)
        done = renumber.run(config.load(third), "origin/main")
        self.assertEqual(done.changes, [("RV-3", "RV-4")])
        support.git(third, "push", "-q", "origin", "HEAD:main")
        support.git(self.ours, "pull", "-q", "--no-rebase", "--no-edit")
        self.merge_branch("late")
        self.assertEqual(self.read("docs/late.md"), "RV-3\n")

    def test_a_third_clone_with_the_same_id_follows_its_own_task(self):
        """The earlier renumbering of RV-2 says nothing about a line that knew neither of its
        tasks, and this clone's own RV-2 is certain."""
        remote, third = self.ours.parent / "remote.git", support.mkdtemp() / "c"
        support.git(self.ours.parent, "clone", "-q", str(remote), str(third))
        support.git(third, "config", "user.name", "third")
        support.git(third, "config", "user.email", "c@example.invalid")  # privacy-ok
        support.git(third, "reset", "-q", "--hard", "HEAD~1")
        self.add(third, 2, "[CORE-002] Third")
        waiting = self.add(third, 7, "[CORE-007] Waiting", deps=("RV-2",))
        replace(third, NOTES, "Last line.", "See RV-2 and CORE-002.")
        self.commit(third, "third")
        support.git(third, "checkout", "-qb", "late")
        (third / "docs/late.md").write_text("RV-2\n")
        self.commit(third, "late work")
        support.git(third, "checkout", "-q", "main")
        self.renumber_and_push()
        merge(third)
        done = renumber.run(config.load(third), "origin/main")
        self.assertEqual(done, renumber.Outcome([("RV-2", "RV-8"), ("CORE-002", "CORE-008")], []))
        self.assertIn("See RV-8 and CORE-008.", (third / NOTES).read_text())
        self.assertIn("RV-8", (third / waiting).read_text())
        support.git(third, "push", "-q", "origin", "HEAD:main")
        support.git(third, "merge", "-q", "--no-ff", "--no-edit", "late")
        late = renumber.run(config.load(third), "origin/main")
        self.assertEqual(late.unattributed, [])
        self.assertEqual((third / "docs/late.md").read_text(), "RV-8\n")


class FlatFilesTest(Clones):
    """The clash of two files with one name is set aside before the merge, as finish does."""

    backend = "flat-files"

    def task(self, number: int, title: str, **facts) -> tuple[str, str]:
        return f"board/tasks/RV-{number}.json", flat_task(number, title, **facts)

    def test_a_task_set_aside_is_renumbered_with_its_references(self):
        theirs = self.add(self.pushed, 2, "[CORE-002] Theirs")
        self.add(self.pushed, 3, "[CORE-003] Blocked", deps=("RV-2",))
        self.push()
        ours = self.add(self.ours, 2, "[CORE-002] Ours")
        self.add(self.ours, 5, "[CORE-005] Waiting", deps=("RV-2",))
        replace(self.ours, NOTES, "Last line.", "See RV-2 and CORE-002.")
        self.commit(self.ours, "ours")
        support.git(self.ours, "mv", ours, "board/tasks/RV-2-unpushed.json")
        self.commit(self.ours, "set aside")
        merge(self.ours)
        done = self.run_it()
        self.assertEqual(done, renumber.Outcome([("RV-2", "RV-6"), ("CORE-002", "CORE-006")], []))
        self.assertEqual((self.ours / theirs).read_bytes(), (self.pushed / theirs).read_bytes())
        self.assertEqual(self.read("board/tasks/RV-6.json"), flat_task(6, "[CORE-006] Ours"))
        tasks = self.tasks()
        self.assertEqual(tasks["RV-5"]["dependencies"], ["RV-6"])
        self.assertEqual(tasks["RV-3"]["dependencies"], ["RV-2"])
        self.assertIn("See RV-6 and CORE-006.", self.read(NOTES))
        self.assertFalse((self.ours / "board/tasks/RV-2-unpushed.json").exists())
        self.assert_clean()

    @support.slow
    def test_only_the_roadmap_id_changes_in_place(self):
        self.add(self.pushed, 2, "[CORE-009] Theirs")
        self.push()
        self.add(self.ours, 4, "[CORE-009] Ours")
        self.commit(self.ours, "ours")
        merge(self.ours)
        self.assertEqual(self.run_it().changes, [("CORE-009", "CORE-010")])
        self.assertEqual(self.read("board/tasks/RV-4.json"), flat_task(4, "[CORE-010] Ours"))
        self.assert_clean()


class BacklogVerbTest(unittest.TestCase):
    """What the CLI writes: a long title is folded, and a file may have CRLF line ends."""

    def setUp(self):
        self.root = support.mkdtemp()
        (self.root / "ravdo.toml").write_text(toml("backlog-md"))
        self.board = board_backend.for_root(self.root)
        self.folder = self.root / "backlog/tasks"
        self.folder.mkdir(parents=True)

    def write(self, name: str, text: str) -> None:
        (self.folder / name).write_bytes(text.encode())

    def test_only_the_ids_change_in_a_folded_title_and_in_crlf_lines(self):
        plain = backlog_task(2, "[CORE-002] A long one") + "RV-2 and CORE-002 stay.\n"
        folded = plain.replace(
            "title: '[CORE-002] A long one'", "title: >-\n  [CORE-002] A long\n  one"
        )
        for text in (plain, folded, plain.replace("\n", "\r\n")):
            self.write("rv-2 - CORE-002-A-long-one.md", text)
            path = self.board.renumber(
                "RV-2", "RV-5", "backlog/tasks/rv-2 - CORE-002-A-long-one.md", "CORE-007"
            )
            self.assertEqual(path, "backlog/tasks/rv-5 - CORE-007-A-long-one.md")
            wanted = text.replace("id: RV-2", "id: RV-5").replace("[CORE-002]", "[CORE-007]")
            self.assertEqual((self.root / path).read_bytes(), wanted.encode())
            self.assertEqual(len(list(self.folder.iterdir())), 1)
            (self.root / path).unlink()

    def test_depending_tasks_follow_only_when_no_other_task_has_the_id(self):
        waiting = backlog_task(4, "[CORE-004] Waits").replace(
            "dependencies: []", "dependencies: [RV-1, rv-2, RV-20]"
        )
        self.write("rv-4 - CORE-004-Waits.md", waiting)
        self.write("rv-2 - CORE-002-A.md", backlog_task(2, "[CORE-002] A"))
        self.write("rv-2 - CORE-003-B.md", backlog_task(2, "[CORE-003] B"))
        file = self.folder / "rv-4 - CORE-004-Waits.md"
        self.board.renumber("RV-2", "RV-5", "backlog/tasks/rv-2 - CORE-003-B.md", None)
        self.assertEqual(file.read_text(), waiting)
        self.board.renumber("RV-2", "RV-6", "backlog/tasks/rv-2 - CORE-002-A.md", None)
        self.assertIn("dependencies: [RV-1, RV-6, RV-20]\n", file.read_text())

    def test_what_it_refuses_changes_nothing(self):
        for title in ("[CORE-002] A", "[CORE-003] B"):
            self.write(f"rv-2 - {slug(title)}.md", backlog_task(2, title))
        before = {p.name: p.read_bytes() for p in self.folder.iterdir()}
        one = {"path": "backlog/tasks/rv-2 - CORE-002-A.md"}
        for code, args, payload in (
            ("not-found", ("RV-9", "RV-10"), None),
            ("conflict", ("RV-2", "RV-5"), None),
            ("not-found", ("RV-2", "RV-5"), {"path": "backlog/tasks/none.md"}),
            ("invalid-input", ("RV-2", "XX-5"), one),
            ("invalid-input", ("RV-2", "RV-2"), one),
            ("invalid-input", ("RV-2",), one),
            ("invalid-input", ("RV-2", "RV-5"), {"path": 1}),
            ("invalid-input", ("RV-2", "RV-2"), {**one, "roadmap": "EN-1"}),
            ("conflict", ("RV-2", "RV-2"), {**one, "roadmap": "CORE-003"}),
        ):
            with self.assertRaises(board_backend.BackendError) as refused:
                self.board.call("renumber", *args, payload=payload)
            self.assertEqual(refused.exception.code, code, (args, payload))
        self.assertEqual({p.name: p.read_bytes() for p in self.folder.iterdir()}, before)

    @support.slow
    def test_an_id_that_may_also_be_a_roadmap_id_is_listed(self):
        """A project whose task prefix is also a roadmap category."""
        at = support.mkdtemp()
        base = {"ravdo.toml": toml("backlog-md"), NOTES: SPACED, INDEX: "x\n"}
        base[".gitignore"] = "\n".join(record_links.IGNORES) + "\n"
        _remote, theirs, ours = support.two_clones(at, base)
        for where, name in ((theirs, "Theirs"), (ours, "Ours")):
            path = where / f"backlog/tasks/rv-2 - RV-00{len(name)}-{name}.md"
            path.parent.mkdir(parents=True)
            path.write_text(backlog_task(2, f"[RV-00{len(name)}] {name}"))
            if where == ours:
                replace(where, NOTES, "Last line.", "See RV-2.")
            support.git(where, "add", "-A")
            support.git(where, "commit", "-qm", name)
        support.git(theirs, "push", "-q")
        merge(ours)
        done = renumber.run(config.load(ours), "origin/main")
        self.assertEqual(done.changes, [("RV-2", "RV-3")])
        self.assertEqual([r.text for r in done.unattributed], ["See RV-2."])


@support.slow
class ConformanceTest(unittest.TestCase):
    def test_the_check_catches_a_verb_that_forgets_the_depending_tasks(self):
        root = support.mkdtemp()
        exe = root / "forgetful"
        exe.write_text(
            "#!/usr/bin/env python3\nimport sys\n"
            f"sys.path.insert(0, {str(support.REPO / 'framework/lib')!r})\n"
            "from ravdo import flat_files\nfrom ravdo.board_sdk import serve\n"
            "flat_files.only_owner = lambda *_: False\n"
            "serve(flat_files.FlatFiles)\n"
        )
        exe.chmod(0o755)
        with support.only_check("renumber"):
            results = board_conformance.run(str(exe), config.Config(root, config.DEFAULTS))
        self.assertEqual([(name, ok) for name, ok, _ in results], [("renumber", False)])
        self.assertIn("the depending task", results[0][2])


if __name__ == "__main__":
    unittest.main()
