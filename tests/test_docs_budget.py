"""Word budgets bound the documents workers carry in context."""

import io
import json
import unittest
from contextlib import redirect_stderr, redirect_stdout
from unittest.mock import patch

import support
from ravdo import config
from test_check import project, run
from test_spelling_hotspots import call


class DocsBudgetTest(unittest.TestCase):
    def write(self, cfg, rel, body):
        path = cfg.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(body, encoding="utf-8")

    def test_all_document_kinds_boundary_and_overrun(self):
        record = "---\nid: doc-cir-1\ntitle: 'CIR-0001: Example'\n---\n"  # the store lists records
        for key, rel, head in (
            ("entry", "AGENTS.md", ""),
            ("entry", "CLAUDE.md", ""),
            ("handoff", "reports/rv-1-handoff.md", ""),
            ("cir", "docs/records/cir/0001-example.md", record),
        ):
            with self.subTest(rel=rel):
                limit = 2 + len(head.split())
                cfg = project(f"[docs_budget]\n{key} = {limit}\n")
                self.write(cfg, ".gitignore", "reports/\n")
                self.write(cfg, rel, head + "one\n two")
                self.assertEqual(call(cfg, "docs-budget")[0], 0)
                self.write(cfg, rel, head + "one two three")
                rc, out = call(cfg, "docs-budget")
                self.assertEqual(rc, 1, out)
                self.assertIn(f"{rel}: {limit + 1} words exceeds {key} budget {limit}", out)

    def test_task_bodies_use_normalized_backend_including_drafts(self):
        from ravdo import docs_budget

        cfg = project("[docs_budget]\ntask_description = 2\n")
        with patch.object(
            docs_budget.board, "load", return_value={"AB-1": {"body": "one two three"}}
        ) as load:
            rc, out = call(cfg, "docs-budget")
        load.assert_called_once_with(cfg.root, include_drafts=True)
        self.assertEqual(rc, 1, out)
        self.assertIn("AB-1: 3 words exceeds task_description budget 2", out)

    def test_check_reports_overrun_and_unrelated_reports_are_not_handoffs(self):
        cfg = project("[check]\njobs = []\n[docs_budget]\nentry = 0\nhandoff = 0\n")
        self.write(cfg, "reports/check/test.log", "unbounded diagnostic")
        self.assertEqual(call(cfg, "docs-budget")[0], 0)
        self.write(cfg, "AGENTS.md", "oversize")
        rc, out = run(cfg)
        self.assertEqual(rc, 1, out)
        self.assertIn("FAILED: docs budget", out)

    def test_invalid_limits_are_errors(self):
        for value in (-1, True, "many"):
            cfg = project("")
            cfg.data.setdefault("docs_budget", {})["entry"] = value
            rc, out = call(cfg, "docs-budget")
            self.assertEqual(rc, 1, out)
            self.assertIn("entry: docs budget must be a nonnegative integer", out)

    def test_bad_table_backend_failure_and_unreadable_document_fail_clearly(self):
        from ravdo import board_backend, docs_budget

        cfg = project("")
        cfg.data["docs_budget"] = False
        self.assertEqual(call(cfg, "docs-budget"), (1, "docs budget: expected a table\n"))
        cfg = project("")
        with patch.object(
            docs_budget.board, "load", side_effect=board_backend.BackendError("unavailable")
        ):
            rc, out = call(cfg, "docs-budget")
        self.assertEqual(rc, 1, out)
        self.assertIn("docs budget: unavailable", out)
        (cfg.root / "AGENTS.md").write_bytes(b"\xff")
        rc, out = call(cfg, "docs-budget")
        self.assertEqual(rc, 1, out)
        self.assertIn("AGENTS.md: cannot read document", out)

    def test_without_claude_a_non_utf8_claude_md_with_no_block_is_skipped(self):
        # UTF-16, and a byte that is never valid UTF-8
        for body in ("\ufeffown notes".encode("utf-16-le"), b"own \xff notes"):
            with self.subTest(body=body):
                cfg = project('[project]\nagents = ["codex"]\n')
                (cfg.root / "CLAUDE.md").write_bytes(body)
                self.assertEqual(call(cfg, "docs-budget"), (0, "docs budget: clean\n"))

    def test_a_non_utf8_claude_md_fails_with_claude_or_with_a_ravdo_block(self):
        block = "<!-- ravdo:begin -->\n<!-- ravdo:end -->\n"
        for agents, body in (
            ('["claude"]', b"\xff"),
            ('["claude", "codex"]', b"\xff"),
            ('["codex"]', b"\xff" + block.encode()),
            ('["codex"]', ("\ufeff" + block).encode("utf-16-le")),
        ):
            with self.subTest(agents=agents, body=body):
                cfg = project(f"[project]\nagents = {agents}\n")
                (cfg.root / "CLAUDE.md").write_bytes(body)
                rc, out = call(cfg, "docs-budget")
                self.assertEqual(rc, 1, out)
                self.assertIn("CLAUDE.md: cannot read document for entry budget", out)

    def test_without_claude_other_documents_still_count_or_fail(self):
        toml = '[project]\nagents = ["codex"]\n[docs_budget]\nentry = 1\n'
        cfg = project(toml)
        self.write(cfg, "CLAUDE.md", "one two")
        rc, out = call(cfg, "docs-budget")
        self.assertEqual(rc, 1, out)
        self.assertIn("CLAUDE.md: 2 words exceeds entry budget 1", out)
        for rel, kind in (("AGENTS.md", "entry"), ("reports/CLAUDE.md-handoff.md", "handoff")):
            with self.subTest(rel=rel):
                cfg = project(toml)
                self.write(cfg, rel, "")
                (cfg.root / rel).write_bytes(b"\xff")
                rc, out = call(cfg, "docs-budget")
                self.assertEqual(rc, 1, out)
                self.assertIn(f"{rel}: cannot read document for {kind} budget", out)
        cfg = project(toml)
        (cfg.root / "CLAUDE.md").mkdir()  # exists, but cannot be read
        rc, out = call(cfg, "docs-budget")
        self.assertEqual(rc, 1, out)
        self.assertIn("CLAUDE.md: cannot read document for entry budget", out)

    def test_symlink_entry_is_skipped(self):
        cfg = project("[docs_budget]\nentry = 0\n")
        self.write(cfg, "external.md", "linked content")
        (cfg.root / "AGENTS.md").symlink_to("external.md")
        self.assertEqual(call(cfg, "docs-budget")[0], 0)

    def test_repository_and_generated_agents_fit_defaults(self):
        from ravdo import blocks, init

        cfg = config.load(support.REPO)
        self.assertEqual(call(cfg, "docs-budget")[0], 0)
        generated = blocks.render(
            init.template("agents.md"), version="0.0.1", prefix="AB", debt_label="review-debt"
        )
        self.assertLessEqual(len(generated.split()), config.DEFAULTS["docs_budget"]["entry"])

    def over_budget(self, *, cir="a b c d e f", tasks=None):
        """A project with cir = 10 (a CIR's frontmatter is 7 words) and task_description = 3."""
        cfg = project("[docs_budget]\ncir = 10\ntask_description = 3\n")
        self.cir(cfg, 1, cir)
        self.tasks = {"AB-1": "one two three four five"} if tasks is None else tasks
        return cfg

    def cir(self, cfg, number, body):
        head = f"---\nid: doc-cir-{number}\ntitle: 'CIR-{number:04d}: Example'\n---\n"
        self.write(cfg, f"docs/records/cir/{number:04d}-example.md", head + body)

    def budget(self, cfg, *args):
        from ravdo import dispatch, docs_budget

        tasks = {key: {"body": body} for key, body in self.tasks.items()}
        with patch.object(docs_budget.board, "load", return_value=tasks):
            with redirect_stdout(io.StringIO()) as out, redirect_stderr(io.StringIO()) as err:
                rc = dispatch.dispatch("docs-budget", list(args), cfg)
        return rc, out.getvalue() + err.getvalue()

    def baseline(self, cfg):
        return json.loads((cfg.root / ".ravdo-docs-budget.json").read_text())

    def test_the_baseline_accepts_existing_documents_until_they_grow(self):
        cfg = self.over_budget()
        rc, out = self.budget(cfg)
        self.assertEqual(rc, 1, out)
        self.assertIn(".ravdo/ravdo docs-budget --baseline", out)
        rc, out = self.budget(cfg, "--baseline")
        self.assertEqual(rc, 0, out)
        self.assertIn("commit", out)
        self.assertEqual(
            self.baseline(cfg), {"cir": {"CIR-0001": 13}, "task_description": {"AB-1": 5}}
        )
        self.assertEqual(self.budget(cfg), (0, "docs budget: clean\n"))

        self.tasks["AB-1"] += " six"
        self.cir(cfg, 1, "a b c d e f g")
        rc, out = self.budget(cfg)
        self.assertEqual(rc, 1, out)
        self.assertIn("AB-1: 6 words exceeds task_description budget 3 (baseline allows 5)", out)
        self.assertIn("14 words exceeds cir budget 10 (baseline allows 13)", out)
        self.assertIn("docs-budget --baseline", out)

    def test_new_documents_still_fail_and_are_not_offered_the_baseline(self):
        cfg = self.over_budget()
        self.budget(cfg, "--baseline")
        self.tasks["AB-2"] = "one two three four"
        self.cir(cfg, 2, "a b c d")
        rc, out = self.budget(cfg)
        self.assertEqual(rc, 1, out)
        self.assertIn("AB-2: 4 words exceeds task_description budget 3", out)
        self.assertIn("0002-example.md: 11 words exceeds cir budget 10", out)
        self.assertNotIn("AB-1:", out)
        self.assertNotIn("--baseline", out)

    def test_a_refresh_drops_and_lowers_entries_and_reports_what_it_accepts(self):
        cfg = self.over_budget(tasks={"AB-1": "a b c d e", "AB-2": "a b c d e"})
        self.budget(cfg, "--baseline")
        self.cir(cfg, 1, "a")
        self.tasks = {"AB-1": "a b c d", "AB-3": "a b c d"}
        rc, out = self.budget(cfg, "--baseline")
        self.assertEqual(rc, 0, out)
        self.assertEqual(
            self.baseline(cfg), {"cir": {}, "task_description": {"AB-1": 4, "AB-3": 4}}
        )
        self.assertIn("accepted AB-3: 4 words", out)
        self.assertNotIn("accepted AB-1", out)
        self.tasks["AB-1"] = "a b c d e f"
        self.assertIn("accepted AB-1: 6 words (was 4)", self.budget(cfg, "--baseline")[1])

    def test_entry_docs_and_handoffs_are_never_baselined(self):
        cfg = project("[docs_budget]\nentry = 0\nhandoff = 0\n")
        self.tasks = {}
        self.write(cfg, "AGENTS.md", "too long")
        self.write(cfg, "reports/rv-1-handoff.md", "too long")
        self.assertEqual(self.budget(cfg, "--baseline")[0], 0)
        self.assertEqual(self.baseline(cfg), {"cir": {}, "task_description": {}})
        rc, out = self.budget(cfg)
        self.assertEqual(rc, 1, out)
        self.assertIn("docs budget: 2 issue(s)", out)
        self.assertNotIn("--baseline", out)

    def test_a_refresh_that_cannot_read_everything_writes_nothing(self):
        from ravdo import board_backend, dispatch, docs_budget

        cfg = self.over_budget()
        self.budget(cfg, "--baseline")
        record = cfg.root / ".ravdo-docs-budget.json"
        before = record.read_bytes()
        with patch.object(
            docs_budget.board, "load", side_effect=board_backend.BackendError("unavailable")
        ):
            with redirect_stdout(io.StringIO()) as out:
                self.assertEqual(dispatch.dispatch("docs-budget", ["--baseline"], cfg), 1)
        self.assertIn("nothing written", out.getvalue())
        self.assertEqual(record.read_bytes(), before)
        (cfg.root / "docs/records/cir/0001-example.md").write_bytes(b"\xff")
        self.assertEqual(self.budget(cfg, "--baseline")[0], 1)
        self.assertEqual(record.read_bytes(), before)

    def test_an_unusable_baseline_and_an_unknown_argument_fail_clearly(self):
        cfg = self.over_budget()
        record = cfg.root / ".ravdo-docs-budget.json"
        for text in ("{", "[]", '{"cir": []}', '{"cir": {"CIR-0001": true}}', '{"entry": {}}'):
            with self.subTest(text=text):
                record.write_text(text)
                rc, out = self.budget(cfg)
                self.assertEqual(rc, 1, out)
                self.assertIn(".ravdo-docs-budget.json: cannot use", out)
        rc, out = self.budget(cfg, "--bogus")
        self.assertEqual(rc, 2, out)
        self.assertIn("usage: ravdo docs-budget [--baseline]", out)

    def test_reading_tiers_are_explicit(self):
        docs = support.REPO / "framework/docs/process"
        for path in docs.glob("*.md"):
            body = path.read_text()
            self.assertRegex(body, r"Reading tier: (worker|coordinator)", path.name)
        contract = (docs / "worker-contract.md").read_text()
        self.assertIn("Only required worker reading", contract)
        self.assertIn("../../templates/handoff.md", contract)
