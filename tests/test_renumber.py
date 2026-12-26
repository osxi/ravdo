"""Record ids that clash with a pushed record are renumbered (ADR-0012, points 6 and 7)."""

import contextlib
import io
import unittest
from pathlib import Path
from unittest.mock import patch

import support
from ravdo import adapter, config, markdown_records, records, records_store, renumber

TOML = '[project]\nname = "x"\nprefix = "RV"\n'
INDEX = markdown_records.INDEX
NOTES = "docs/notes.md"
OURS = "docs/records/cdr/0002-ours.md"
RENAMED = "docs/records/cdr/0003-ours.md"
THEIRS = "docs/records/cdr/0002-theirs.md"
SPACED = "First line.\n\n\n\nMiddle line.\n\n\n\nLast line.\n"


def seed(at: Path) -> dict[str, str]:
    (at / "ravdo.toml").write_text(TOML)
    records.new("cdr", "Shared", at)
    kept = ("ravdo.toml", INDEX, "docs/records/cdr/0001-shared.md")
    return {rel: (at / rel).read_text() for rel in kept} | {NOTES: SPACED}


def commit(root: Path, subject: str) -> str:
    support.git(root, "add", "-A", "--", "docs", "ravdo.toml")
    support.git(root, "commit", "-qm", subject)
    return support.git(root, "rev-parse", "HEAD")


def replace(root: Path, rel: str, old: str, new: str) -> None:
    text = (root / rel).read_bytes().decode()
    assert old in text, (old, text)
    (root / rel).write_bytes(text.replace(old, new).encode())


def merge(root: Path) -> None:
    """Merge the fetched branch; a conflict in the generated index takes either side."""
    support.git(root, "fetch", "-q")
    try:
        support.git(root, "merge", "-q", "--no-edit", "origin/main")
    except AssertionError:
        conflicts = support.git(root, "diff", "--name-only", "--diff-filter=U").splitlines()
        if conflicts != [INDEX]:
            raise
        support.git(root, "checkout", "--theirs", "--", INDEX)
        support.git(root, "add", "--", INDEX)
        support.git(root, "commit", "-q", "--no-edit")


class RenumberTest(unittest.TestCase):
    def setUp(self):
        at = support.mkdtemp()
        (at / "seed").mkdir()
        _remote, self.pushed, self.ours = support.two_clones(at / "clones", seed(at / "seed"))

    def push(self, *titles: str, notes: tuple[str, str] | None = None) -> None:
        for title in titles or ("Theirs",):
            records.new("cdr", title, self.pushed)
        if notes:
            replace(self.pushed, NOTES, *notes)
        commit(self.pushed, "theirs")
        support.git(self.pushed, "push", "-q", "origin", "main")

    def make_ours(self, *titles: str, notes: tuple[str, str] | None = None) -> None:
        for title in titles or ("Ours",):
            records.new("cdr", title, self.ours)
        if notes:
            replace(self.ours, NOTES, *notes)
        commit(self.ours, "ours")

    def run_it(self) -> renumber.Outcome:
        return renumber.run(config.load(self.ours), "origin/main")

    def read(self, rel: str) -> str:
        return (self.ours / rel).read_text()

    def assert_clean(self):
        self.assertEqual(records.validate(self.ours), [])
        self.assertEqual(support.git(self.ours, "status", "--porcelain", "-uno"), "")

    def test_the_unpushed_record_moves_and_the_pushed_one_is_byte_identical(self):
        self.push()
        self.make_ours()
        merge(self.ours)
        self.assertTrue(
            markdown_records.validate(self.ours), "the merge has two records with one id"
        )
        done = self.run_it()
        self.assertEqual(done.changes, [("CDR-0002", "CDR-0003")])
        self.assertEqual(done.unattributed, [])
        self.assertEqual((self.ours / THEIRS).read_bytes(), (self.pushed / THEIRS).read_bytes())
        self.assertFalse((self.ours / OURS).exists())
        text = self.read(RENAMED)
        for line in ("id: decision-cdr-3", "title: 'CDR-0003: Ours'", "# CDR-0003: Ours"):
            self.assertIn(line, text.splitlines())
        self.assertIn("[CDR-0003: Ours](cdr/0003-ours.md)", self.read(INDEX))
        self.assert_clean()

    def test_the_renumbering_is_a_commit_of_its_own_with_a_line_per_id(self):
        self.push("Theirs", "Theirs too")
        self.make_ours("Ours", "Ours too")
        merge(self.ours)
        before = support.git(self.ours, "rev-parse", "HEAD")
        done = self.run_it()
        self.assertEqual(done.changes, [("CDR-0002", "CDR-0004"), ("CDR-0003", "CDR-0005")])
        self.assertEqual(support.git(self.ours, "rev-parse", "HEAD~1"), before)
        body = support.git(self.ours, "log", "-1", "--format=%b").splitlines()
        self.assertEqual(
            body[:2], ["Renumbered: CDR-0002 -> CDR-0004", "Renumbered: CDR-0003 -> CDR-0005"]
        )
        theirs = support.git(self.pushed, "rev-parse", "HEAD")
        ours = support.git(self.ours, "log", "--format=%H", "--grep=^ours$")
        self.assertEqual(
            body[2:],
            ["", *(f"Renumbered-from: CDR-000{n} {ours} {theirs}" for n in (2, 3))],
        )
        self.assert_clean()

    def test_references_in_unpushed_work_follow_and_pushed_ones_stay(self):
        self.push(notes=("First line.", "First line, see CDR-0002."))
        self.make_ours(notes=("Last line.", "See CDR-0002, decision-cdr-2, cdr-2 and CDR-0001."))
        replace(self.ours, OURS, "**Context.** ", "**Context.** CDR-0002 is new.")
        (self.ours / "docs/links.md").write_text(
            "[it](records/cdr/0002-ours.md)\r\nCDR-00021 CDR-20 XCDR-0002 CDR-0002x\r\n"
        )
        (self.ours / "docs/caf\u00e9 [1].md").write_text("CDR-0002\n")
        (self.ours / "docs/data.bin").write_bytes(b"\0CDR-0002\n")
        commit(self.ours, "ours, second part")
        merge(self.ours)
        done = self.run_it()
        self.assertEqual(done.unattributed, [])
        notes = self.read(NOTES)
        self.assertIn("First line, see CDR-0002.\n", notes)
        self.assertIn("See CDR-0003, decision-cdr-3, cdr-3 and CDR-0001.\n", notes)
        self.assertIn("**Context.** CDR-0003 is new.", self.read(RENAMED))
        self.assertEqual(
            (self.ours / "docs/links.md").read_bytes(),
            b"[it](records/cdr/0003-ours.md)\r\nCDR-00021 CDR-20 XCDR-0002 CDR-0002x\r\n",
        )
        self.assertEqual(self.read("docs/caf\u00e9 [1].md"), "CDR-0003\n")
        self.assertEqual((self.ours / "docs/data.bin").read_bytes(), b"\0CDR-0002\n")
        self.assert_clean()

    def test_a_record_of_another_kind_with_the_same_file_name_keeps_its_links(self):
        self.push()
        self.make_ours()
        for title in ("Shared", "Ours"):
            path = records.new("adr", title, self.ours)
        path.write_text(path.read_text() + "[self](0002-ours.md) [cdr](../cdr/0002-ours.md)\n")
        (self.ours / "docs/links.md").write_text(
            "[adr](records/adr/0002-ours.md)\n[cdr](records/cdr/0002-ours.md)\n0002-ours\n"
        )
        commit(self.ours, "an adr with the same name")
        merge(self.ours)
        self.assertEqual(self.run_it().unattributed, [])
        self.assertEqual(
            self.read("docs/links.md"),
            "[adr](records/adr/0002-ours.md)\n[cdr](records/cdr/0003-ours.md)\n0003-ours\n",
        )
        self.assertIn(
            "[self](0002-ours.md) [cdr](../cdr/0003-ours.md)",
            self.read("docs/records/adr/0002-ours.md"),
        )

    def test_a_line_written_with_both_records_in_view_is_listed(self):
        self.push()
        self.make_ours()
        merge(self.ours)
        replace(self.ours, NOTES, "Last line.", "After the merge: CDR-0002.")
        replace(self.ours, NOTES, "Middle line.", "[it](records/cdr/0002-ours.md)")
        commit(self.ours, "written later")
        done = self.run_it()
        later = "After the merge: CDR-0002."
        line = self.read(NOTES).splitlines().index(later) + 1
        self.assertEqual(done.unattributed, [renumber.Reference(NOTES, line, later)])
        self.assertIn("0003-ours.md", self.read(NOTES), "a file name says which record it means")

    def test_a_line_both_sides_changed_is_listed(self):
        self.push(notes=("Middle line.", "Middle: CDR-0002 by them."))
        self.make_ours(notes=("Middle line.", "Middle: CDR-0002 by us."))
        with self.assertRaises(AssertionError):
            merge(self.ours)
        support.git(self.ours, "checkout", "--theirs", "--", INDEX)
        text = SPACED.replace("Middle line.", "Middle: CDR-0002 by them and us.")
        (self.ours / NOTES).write_text(text)
        commit(self.ours, "merged by hand")
        done = self.run_it()
        self.assertEqual([r.text for r in done.unattributed], ["Middle: CDR-0002 by them and us."])
        self.assertEqual(self.read(NOTES), text)

    def test_the_same_line_added_on_both_sides_is_listed(self):
        same = ("Middle line.", "Decided in CDR-0002.")
        self.push(notes=same)
        self.make_ours(notes=same)
        merge(self.ours)
        done = self.run_it()
        self.assertEqual([r.text for r in done.unattributed], ["Decided in CDR-0002."])
        self.assertIn("Decided in CDR-0002.", self.read(NOTES))

    def test_a_pushed_line_in_a_file_that_unpushed_work_renamed_stays(self):
        body = SPACED.replace("Middle line.", "By them: CDR-0002.")
        self.push(notes=("Middle line.", "By them: CDR-0002."))
        self.make_ours()
        merge(self.ours)
        support.git(self.ours, "mv", NOTES, "docs/moved.md")
        commit(self.ours, "moved")
        self.assertEqual(self.run_it().unattributed, [])
        self.assertEqual(self.read("docs/moved.md"), body)

    def test_without_a_clash_nothing_is_written(self):
        self.push()
        merge(self.ours)
        self.make_ours()
        before = support.git(self.ours, "rev-parse", "HEAD")
        self.assertEqual(self.run_it(), renumber.Outcome([], []))
        self.assertEqual(support.git(self.ours, "rev-parse", "HEAD"), before)

    def test_a_store_without_the_verb_is_named_and_nothing_changes(self):
        self.push()
        self.make_ours()
        merge(self.ours)
        before = support.git(self.ours, "rev-parse", "HEAD")
        verbs = tuple(v for v in markdown_records.VERBS if v != "renumber")
        with patch.object(markdown_records, "VERBS", verbs):
            with self.assertRaises(renumber.Stopped) as stopped:
                self.run_it()
        for word in ("markdown-files", "renumber", "CDR-0002", OURS):
            self.assertIn(word, str(stopped.exception))
        self.assertEqual(support.git(self.ours, "rev-parse", "HEAD"), before)
        self.assertEqual(support.git(self.ours, "status", "--porcelain", "-uno"), "")

    def test_it_stops_before_a_merge_and_on_uncommitted_changes(self):
        self.push()
        self.make_ours()
        support.git(self.ours, "fetch", "-q")
        with self.assertRaisesRegex(renumber.Stopped, "origin/main"):
            self.run_it()
        merge(self.ours)
        replace(self.ours, NOTES, "Last", "Changed")
        with self.assertRaisesRegex(renumber.Stopped, "uncommitted"):
            self.run_it()

    def test_two_unpushed_records_with_the_pushed_id_stop_it(self):
        self.push()
        self.make_ours()
        copy = self.read(OURS).replace("Ours", "Again")
        (self.ours / "docs/records/cdr/0002-again.md").write_text(copy)
        commit(self.ours, "again")
        merge(self.ours)
        with self.assertRaisesRegex(renumber.Stopped, "0002-again.md.*0002-ours.md"):
            self.run_it()

    def test_a_separate_workflow_repository_is_the_only_one_changed(self):
        self.push()
        self.make_ours()
        merge(self.ours)
        _remote, code, _other = support.two_clones(support.mkdtemp(), {"a.txt": "CDR-0002\n"})
        done = renumber.run(config.load(code, self.ours), "origin/main")
        self.assertEqual(done.changes, [("CDR-0002", "CDR-0003")])
        self.assertEqual(support.git(code, "status", "--porcelain"), "")
        self.assertEqual((code / "a.txt").read_text(), "CDR-0002\n")
        self.assert_clean()


class RenumberVerbTest(unittest.TestCase):
    def setUp(self):
        self.root = support.mkdtemp()
        (self.root / "ravdo.toml").write_text(TOML)
        for title in ("One", "Two"):
            records.new("cdr", title, self.root)
        self.store = records_store.for_root(self.root)

    def refuse(self, code: str, *args: str, payload: dict | None = None):
        before = files(self.root)
        with self.assertRaises(adapter.AdapterError) as refused:
            self.store.call("renumber", *args, payload=payload)
        self.assertEqual(refused.exception.code, code, refused.exception)
        self.assertEqual(files(self.root), before)

    def test_only_the_id_title_and_heading_change(self):
        path = self.root / "docs/records/cdr/0002-two.md"
        path.write_text(
            path.read_text().replace("---\n\n#", "extra: kept\n---\n\n#") + "CDR-0002\n"
        )
        before = path.read_text()
        rec = self.store.call("renumber", "decision-cdr-2", "decision-cdr-7")["record"]
        self.assertEqual((rec["number"], rec["title"]), (7, "CDR-0007: Two"))
        self.assertFalse(path.exists())
        wanted = before.replace("decision-cdr-2", "decision-cdr-7").replace(
            "CDR-0002: Two", "CDR-0007: Two"
        )
        self.assertEqual((self.root / rec["path"]).read_text(), wanted)

    def test_what_it_refuses_changes_nothing(self):
        old = "decision-cdr-2"
        self.refuse("not-found", "decision-cdr-9", "decision-cdr-10")
        self.refuse("conflict", old, "decision-cdr-1")
        for bad in ("decision-adr-7", "decision-cdr-10000", "decision-cdr-0", "CDR-0007"):
            self.refuse("invalid-input", old, bad)
        self.refuse("invalid-input", old)
        self.refuse("not-found", old, "decision-cdr-7", payload={"path": "docs/elsewhere.md"})

    def test_a_shared_id_needs_the_path(self):
        two = self.root / "docs/records/cdr/0002-two.md"
        (two.parent / "0002-other.md").write_text(two.read_text().replace("Two", "Other"))
        ids = ("decision-cdr-2", "decision-cdr-3")
        self.refuse("conflict", *ids)
        path = {"path": "docs/records/cdr/0002-other.md"}
        rec = self.store.call("renumber", *ids, payload=path)["record"]
        self.assertEqual(rec["path"], "docs/records/cdr/0003-other.md")
        self.assertTrue(two.is_file())

    def test_the_conformance_check_catches_a_verb_that_changes_the_body(self):
        from ravdo import records_conformance

        real = markdown_records.renumbered

        def careless(*args):
            return real(*args) + "More.\n"

        name = "renumber (optional)"
        with support.only_check(name), contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(records_conformance.run("markdown-files"), [(name, True, "")])
            with patch.object(markdown_records, "renumbered", careless):
                results = in_process_conformance()
        self.assertEqual([ok for _name, ok, _detail in results], [False], results)


def in_process_conformance():
    """The profile suite on the bundled store in this process, so that a patch reaches it."""
    from ravdo import records_conformance

    real = records_store.Store

    def store(cfg, name, path, in_process=True):
        return real(cfg, name, path, in_process=True)

    with patch.object(records_store, "Store", store):
        return records_conformance.run("markdown-files")


def files(root: Path) -> dict[str, bytes]:
    return {str(p.relative_to(root)): p.read_bytes() for p in root.rglob("*") if p.is_file()}


if __name__ == "__main__":
    unittest.main()
