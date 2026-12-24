import contextlib
import io
import os
import subprocess
import unittest
from pathlib import Path
from unittest.mock import patch

import support  # noqa: F401
from ravdo import (  # noqa: E402
    backlog_md,
    board,
    config,
    dispatch,
    init,
    record_links,
    records,
)
from ravdo.markdown_records import INDEX, parse  # noqa: E402


def tree() -> Path:
    d = support.mkdtemp()
    for k in (
        "docs/records/adr",
        "docs/records/cdr",
        "docs/records/cir",
        "backlog/decisions",
        "backlog/docs",
    ):
        (d / k).mkdir(parents=True)
    return d


class RecordLinksTest(unittest.TestCase):
    """RV-398: git ignores the Backlog links, so a clone has none until a command makes them."""

    def setUp(self):
        self.root = tree()
        records.new("adr", "Round widgets", self.root)
        records.new("cir", "Made them", self.root)
        self.folder = self.root / "backlog/decisions"
        self.link = self.folder / "decision-adr-1 - ADR-0001 Round widgets.md"

    def git(self, *args):
        return subprocess.run(
            ["git", "-C", str(self.root), *args], check=True, capture_output=True, text=True
        ).stdout

    def test_a_missing_link_passes_and_a_stale_or_wrong_one_fails(self):
        self.assertTrue(self.link.is_file())
        self.link.unlink()
        self.assertEqual(records.validate(self.root), [])
        self.link.symlink_to("../../docs/records/README.md")
        self.assertIn("stale Backlog link", "".join(records.validate(self.root)))
        gone = self.folder / "decision-cdr-9 - CDR-0009 Gone.md"
        gone.symlink_to("../../docs/records/cdr/0009-gone.md")
        self.assertEqual(len(records.validate(self.root)), 2)
        records.sync(self.root)
        self.assertEqual(records.validate(self.root), [])
        self.assertIn("Round widgets", self.link.read_text())
        self.assertFalse(gone.is_symlink())

    def test_the_users_own_files_and_links_are_left_alone(self):
        mine = self.folder / "decision-1 - mine.md"
        mine.write_text("mine\n")
        own = self.folder / "decision-2 - link.md"
        own.symlink_to("nowhere.md")
        self.assertEqual(records.validate(self.root), [])
        self.link.unlink()
        self.link.write_text("a real file\n")
        self.assertIn("rename it", "".join(records.validate(self.root)), "git would hide it")
        records.sync(self.root)
        self.assertEqual(self.link.read_text(), "a real file\n")
        self.assertEqual(mine.read_text(), "mine\n")
        self.assertTrue(own.is_symlink())

    def test_the_board_command_makes_missing_links_and_git_status_stays_clean(self):
        cfg = config.of(self.root)
        self.git("init", "-q")
        (self.folder / "decision-1 - mine.md").write_text("mine\n")
        self.link.unlink()
        seen = []

        def cli(*_args):
            seen.append(self.link.is_symlink())
            return 0

        with patch.object(backlog_md, "passthrough", cli):
            dispatch.cmd_backlog(cfg, ["decision", "list"])  # no ignore lines: it would show
            (self.root / ".gitignore").write_text(init.ignore_lines(cfg))
            before = self.git("status", "--porcelain", "-uall")
            dispatch.cmd_backlog(cfg, ["decision", "list"])
        self.assertEqual(seen, [False, True])
        self.assertEqual(self.git("status", "--porcelain", "-uall"), before)
        self.assertIn("decision-1 - mine.md", before)
        self.assertNotIn("decision-adr", before)
        other = cfg.having({"board": {"backend": "sqlite"}})
        self.assertNotIn("decision", init.ignore_lines(other))

    @unittest.skipIf(os.geteuid() == 0, "root writes anywhere")
    def test_a_read_only_board_does_not_fail(self):
        self.git("init", "-q")
        (self.root / ".gitignore").write_text(init.ignore_lines(config.of(self.root)))
        self.link.unlink()
        self.folder.chmod(0o555)
        self.addCleanup(self.folder.chmod, 0o755)
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            record_links.make(config.of(self.root))
            self.assertEqual(err.getvalue(), "")
            self.assertEqual(records.sync(self.root), 0)
        self.assertIn("record links not written", err.getvalue())
        self.assertEqual(records.validate(self.root), [])


class RecordsTest(unittest.TestCase):
    def test_status_change_sync_and_check_is_one_step(self):
        for kind in ("adr", "cdr"):
            for status in ("accepted", "rejected", "superseded", "deprecated"):
                with self.subTest(kind=kind, status=status):
                    d = tree()
                    path = records.new(kind, "Synthetic choice", d)
                    path.write_text(path.read_text().replace("proposed", status))
                    self.assertTrue(records.validate(d), "status change stales the index")
                    out = io.StringIO()
                    with contextlib.redirect_stdout(out):
                        self.assertEqual(records.main(["sync", "--check"], d), 0)
                        self.assertEqual(records.main(["check"], d), 0)
                    self.assertIn("records: clean", out.getvalue())
                    self.assertIn(f"({status})", (d / INDEX).read_text())
                    self.assertEqual(records.proposed(d), [])

    def test_sync_and_check_reports_invalid_status_edit(self):
        d = tree()
        path = records.new("adr", "Synthetic choice", d)
        path.write_text(path.read_text().replace("Status: proposed", "Status: accepted"))
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(records.main(["sync", "--check"], d), 1)
        self.assertIn("disagrees", out.getvalue())

    def test_proposed_records_wait_in_index_and_ready_until_resolved(self):
        d = tree()
        (d / "backlog/milestones").mkdir()
        pending = [records.new(kind, f"Choose {kind}", d) for kind in ("adr", "cdr")]
        records.new("cir", "Completed slice", d)

        def ready_output():
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                self.assertEqual(board.main(["--lane", "core"], d), 0)
            return out.getvalue()

        for path in pending:
            self.assertIn(
                f"]({path.parent.name}/{path.name}) (proposed; waiting on the human)",
                (d / INDEX).read_text(),
            )
        output = ready_output()
        self.assertIn("ADR-0001 (waiting on the human)", output)
        self.assertIn("CDR-0001 (waiting on the human)", output)
        self.assertIn("possible fork gate (proposed records): ADR-0001, CDR-0001", output)
        self.assertNotIn("CIR-0001", output)
        for path, status in zip(pending, ("accepted", "rejected"), strict=True):
            path.write_text(path.read_text().replace("proposed", status))
        records.sync(d)
        self.assertNotIn("waiting on the human", (d / INDEX).read_text())
        self.assertNotIn("proposed records", ready_output())

    def test_records_tool_supplies_spike_task_template_with_project_prefix(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(records.main(["template", "spike"], tree(), prefix="RV"), 0)
        body = out.getvalue()
        self.assertIn("## Question", body)
        self.assertIn("## Time box", body)
        self.assertIn("## Record outcome", body)
        self.assertIn("RV-n", body)
        self.assertNotIn("{prefix}", body)

    def test_ravdo_repo_is_clean(self):
        self.assertEqual(records.validate(support.REPO), [])

    def test_new_creates_numbered_file_link_and_index(self):
        d = tree()
        p = records.new("cdr", "Use thing: because", d, today="2026-01-02", prefix="AB")
        self.assertEqual(p.name, "0001-use-thing-because.md")
        self.assertEqual(records.validate(d), [])
        self.assertEqual(len(list((d / "backlog/decisions").glob("decision-cdr-1 - *.md"))), 1)
        self.assertIn("cdr/0001-use-thing-because.md", (d / INDEX).read_text())
        self.assertEqual(records.new("cdr", "Second", d).name, "0002-second.md")

    def test_new_cir_from_handoff_seeds_body_from_the_cir_draft(self):
        d = tree()
        handoff = d / "h.md"
        handoff.write_text(
            "# AB-1: slice\n\n## CIR draft\n\nStatus: done 2026-01-02\n\n"
            "**Scope / outcome.** Did it.\n\n```\n## in a fence\n```\n\n"
            "## Implementation notes (worker)\n\nNotes.\n\n## Fresh-start reachability\n\n"
            "Reachable.\n\nHANDOFF COMPLETE\n",
            encoding="utf-8",
        )
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            rc = records.main(["new", "cir", "Slice", "--from-handoff", str(handoff)], d)
        self.assertEqual(rc, 0)
        text = (d / out.getvalue().strip()).read_text()
        _, body = parse(text)
        self.assertTrue(body.lstrip().startswith("# CIR-0001: Slice\n\nStatus: done"))
        self.assertTrue(
            body.endswith(
                "## Implementation notes (worker)\n\n## Integration notes (coordinator)\n"
            )
        )
        self.assertIn("**Scope / outcome.** Did it.", text)
        self.assertIn("## Implementation notes (worker)", text)
        self.assertNotIn("Reachable.", text)
        self.assertEqual(records.validate(d), [])

    def test_new_cir_from_handoff_without_a_draft_fails_and_creates_nothing(self):
        d = tree()
        handoff = d / "h.md"
        handoff.write_text("## Changes (files)\n\nx\n", encoding="utf-8")
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            rc = records.main(["new", "cir", "Slice", "--from-handoff", str(handoff)], d)
        self.assertEqual(rc, 1)
        self.assertIn("CIR draft", err.getvalue())
        self.assertEqual(list((d / "docs/records/cir").glob("0*.md")), [])

    def test_new_cir_from_handoff_replaces_the_drafts_leading_title(self):
        d = tree()
        handoff = d / "h.md"
        handoff.write_text(
            "## CIR draft\n\n# CIR: Draft title\n\nStatus: done 2026-01-02\n\n"
            "**Scope / outcome.** Did it.\n\n```\n# Keep fenced heading\n```\n\n"
            "## Details\n\nKeep details.\n\n## Fresh-start reachability\n\nReachable.\n",
            encoding="utf-8",
        )
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            rc = records.main(["new", "cir", "Slice", "--from-handoff", str(handoff)], d)
        self.assertEqual(rc, 0)
        _, body = parse((d / out.getvalue().strip()).read_text())
        self.assertTrue(body.lstrip().startswith("# CIR-0001: Slice\n\nStatus: done"))
        self.assertNotIn("# CIR: Draft title", body)
        self.assertIn("```\n# Keep fenced heading\n```", body)
        self.assertIn("## Details\n\nKeep details.", body)
        self.assertNotIn("Reachable.", body)
        self.assertEqual(records.validate(d), [])

    def test_new_cir_from_handoff_refuses_a_not_needed_draft(self):
        for draft in ("Not needed.", "**Not needed**: plain task.\n\nHANDOFF COMPLETE"):
            d = tree()
            handoff = d / "h.md"
            handoff.write_text(f"## CIR draft\n\n{draft}\n", encoding="utf-8")
            err = io.StringIO()
            with contextlib.redirect_stderr(err):
                rc = records.main(["new", "cir", "Slice", "--from-handoff", str(handoff)], d)
            self.assertEqual(rc, 1)
            self.assertIn("says no CIR is needed", err.getvalue())
            self.assertEqual(list((d / "docs/records/cir").glob("0*.md")), [])

    def test_new_cir_from_handoff_drops_a_title_after_the_reason(self):
        d = tree()
        handoff = d / "h.md"
        handoff.write_text(
            "## CIR draft\n\nNeeded: a\nrisk.\n\n# CIR: Draft title\n\nDid it.\n",
            encoding="utf-8",
        )
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            rc = records.main(["new", "cir", "Slice", "--from-handoff", str(handoff)], d)
        self.assertEqual(rc, 0)
        _, body = parse((d / out.getvalue().strip()).read_text())
        self.assertIn("# CIR-0001: Slice\n\nNeeded: a\nrisk.\n\nDid it.", body)
        self.assertNotIn("Draft title", body)

    def test_from_handoff_only_applies_to_cir(self):
        d = tree()
        with contextlib.redirect_stderr(io.StringIO()):
            rc = records.main(["new", "adr", "X", "--from-handoff", "h.md"], d)
        self.assertEqual(rc, 2)

    def test_templates_carry_the_project_prefix(self):
        d = tree()
        cir = records.new("cir", "Done thing", d, prefix="RV")
        adr = records.new("adr", "Pick thing", d, prefix="RV")
        self.assertIn("Tasks: RV-n", cir.read_text())
        self.assertIn("**Links.** RV-n", adr.read_text())

    def test_stale_index_detected(self):
        d = tree()
        records.new("adr", "x", d)
        (d / INDEX).write_text("hand edited\n")
        self.assertTrue(any("stale" in p for p in records.validate(d)))
        records.sync(d)
        self.assertEqual(records.validate(d), [])

    def test_missing_frontmatter_detected(self):
        d = tree()
        (d / "docs/records/adr/0001-x.md").write_text("# ADR-0001: x\n\nStatus: accepted\n")
        self.assertTrue(any("missing frontmatter" in p for p in records.validate(d)))

    def test_body_status_must_match_frontmatter(self):
        d = tree()
        p = records.new("adr", "y", d)
        p.write_text(p.read_text().replace("Status: proposed", "Status: accepted"))
        self.assertTrue(any("disagrees" in x for x in records.validate(d)))


if __name__ == "__main__":
    unittest.main()
