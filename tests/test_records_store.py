"""The records profile is substitutable, including callers inside bundled commands."""

import contextlib
import io
import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import support
from ravdo import adapter, board, check, config, doctor, record_links, records, records_store
from support import slow

FIXTURE = support.REPO / "tests/fixtures/ravdo-records-synthetic"


class RecordsStoreTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name).resolve()
        (self.root / "ravdo.toml").write_text(f'[records]\nstore = "{FIXTURE}"\n')

    @slow
    def test_bundled_and_byo_pass_the_same_profile_suite(self):
        from ravdo import records_conformance

        for spec in ("markdown-files", str(FIXTURE)):
            with self.subTest(store=spec):
                results = records_conformance.run(spec)
                self.assertGreaterEqual(len(results), 12)
                self.assertEqual([r for r in results if not r[1]], [], results)

    @slow
    def test_an_unsafe_advertised_path_fails_the_profile_suite(self):
        from ravdo import records_conformance

        bad = ("/synthetic/records", "../outside")  # one run names both
        spec = support.advertising(FIXTURE, ["docs/records", *bad])
        with support.only_check("advertised paths"):
            results = records_conformance.run(str(spec))
        failed = {name: detail for name, ok, detail in results if not ok}
        self.assertEqual(list(failed), ["advertised paths"])
        for path in bad:
            self.assertIn(repr(path), failed["advertised paths"])

    def test_public_new_sync_check_and_board_read_the_selected_store(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(records.main(["new", "adr", "Synthetic choice"], self.root), 0)
            self.assertEqual(records.main(["check"], self.root), 0)
            self.assertEqual(board.main([], self.root), 0)
        self.assertIn("ADR-0001", out.getvalue())
        self.assertIn("waiting on the human", out.getvalue())
        self.assertFalse((self.root / "docs/records").exists())
        links = list((self.root / "backlog/decisions").glob("*.md"))
        self.assertEqual(len(links), 1)
        self.assertIn("Synthetic choice", links[0].read_text())
        data = json.loads((self.root / "synthetic-records.json").read_text())
        data[0]["status"] = "accepted"
        (self.root / "synthetic-records.json").write_text(json.dumps(data))
        self.assertEqual(records.proposed(self.root), [])
        self.assertTrue(records.validate(self.root), "stale views must be detected")
        with contextlib.redirect_stdout(out):
            self.assertEqual(records.main(["sync", "--check"], self.root), 0)
        self.assertEqual(records.validate(self.root), [])

    def test_check_passes_on_a_fresh_clone_without_the_disposable_views(self):
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(records.main(["new", "adr", "Synthetic choice"], self.root), 0)
        # A fresh clone keeps the committed store; the ignored views and links are gone.
        shutil.rmtree(self.root / "reports")
        self.assertEqual(records.validate(self.root), [])
        shutil.rmtree(self.root / "backlog")
        self.assertEqual(records.validate(self.root), [])
        self.assertFalse((self.root / "reports/records").exists(), "check must not repair")
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(records.main(["sync"], self.root), 0)
        self.assertTrue(list((self.root / "reports/records").glob("*.md")))
        self.assertEqual(records.validate(self.root), [])

    def test_check_quick_gate_uses_the_store(self):
        cfg = config.load(self.root)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            step = dict(check.quick_steps(cfg))["records"]
            self.assertEqual(step(), 1)
        self.assertIn("synthetic index is stale", out.getvalue())

    def test_doctor_reports_selected_store_and_missing_selection_is_an_error(self):
        cfg = config.load(self.root)
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)
        (self.root / ".gitignore").write_text(record_links.ignore_lines(cfg))
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            records.main(["new", "adr", "Synthetic choice"], self.root)
            shutil.rmtree(self.root / "backlog/decisions")
            shutil.rmtree(self.root / "reports")
            doctor.main(cfg)
        links = list((self.root / "backlog/decisions").glob("*.md"))
        self.assertIn("Synthetic choice", links[0].read_text(), "doctor makes the links")
        self.assertIn(f"records store {FIXTURE}", out.getvalue())
        (self.root / "ravdo.toml").write_text('[records]\nstore = "missing-synthetic"\n')
        with self.assertRaisesRegex(adapter.AdapterError, "records.*missing-synthetic"):
            records.proposed(self.root)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(doctor.main(config.load(self.root)), 1)
        self.assertIn("MISSING", out.getvalue())

    def test_named_store_selection_and_protocol_mismatch(self):
        from ravdo import records_store

        folder = self.root / ".ravdo-plugins"
        folder.mkdir()
        shutil.copy2(FIXTURE, folder / "ravdo-records-synthetic")
        (self.root / "ravdo.toml").write_text('[records]\nstore = "synthetic"\n')
        store = records_store.for_root(self.root)
        self.assertEqual(store.path, folder / "ravdo-records-synthetic")
        self.assertEqual(store.call("list"), {"records": []})
        store._capabilities = None
        with patch.object(store, "exchange", return_value=(0, {"protocol": 999})):
            with self.assertRaisesRegex(adapter.AdapterError, "protocol 999"):
                store.call("list")

    def test_invalid_selection_does_not_silently_use_the_default(self):
        for value in ("false", '""', "42"):
            with self.subTest(value=value):
                (self.root / "ravdo.toml").write_text(f"[records]\nstore = {value}\n")
                with self.assertRaisesRegex(adapter.AdapterError, "records store"):
                    records.proposed(self.root)

    def test_bundled_optimization_and_executable_return_identical_results(self):
        from ravdo import records_store

        (self.root / "ravdo.toml").write_text("")
        bundled = records_store.for_root(self.root)
        executable = records_store.Store(bundled.cfg, bundled.name, bundled.path)
        self.assertTrue(bundled.in_process)
        first = bundled.call("create", payload={"kind": "adr", "title": "Synthetic choice"})[
            "record"
        ]
        for verb, args in (
            ("capabilities", []),
            ("list", []),
            ("get", [first["id"]]),
            ("validate", []),
        ):
            self.assertEqual(bundled.call(verb, *args), executable.call(verb, *args))
        bundled.call("sync")
        self.assertEqual(bundled.call("sync"), executable.call("sync"))

    def test_invalid_store_output_is_an_actionable_host_error(self):
        from ravdo import records_store

        backend = records_store.for_root(self.root)

        for response in (
            {"records": [None]},
            {"records": [{"kind": "adr"}]},
            {"records": [{"kind": "adr", "number": 1, "status": []}]},
        ):
            with patch.object(backend, "exchange", return_value=(0, response)):
                backend.negotiate = False
                with self.assertRaisesRegex(adapter.AdapterError, "records.*list"):
                    backend.call("list")

    def test_docs_budget_measures_cirs_from_the_selected_store(self):
        from ravdo import docs_budget

        (self.root / "ravdo.toml").write_text(
            f'[records]\nstore = "{FIXTURE}"\n[docs_budget]\ncir = 3\n'
        )
        cfg = config.load(self.root)
        store = records_store.resolve(cfg)
        store.call("create", payload={"kind": "cir", "title": "Short", "body": "one two"})
        store.call("create", payload={"kind": "cir", "title": "Long", "body": "a b c d e f"})
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(docs_budget.main(cfg), 1)
        self.assertIn("CIR-0002", out.getvalue())
        self.assertNotIn("CIR-0001", out.getvalue())
        with contextlib.redirect_stdout(io.StringIO()):  # a baseline keys such records by label
            self.assertEqual(docs_budget.main(cfg, ["--baseline"]), 0)
            self.assertEqual(docs_budget.main(cfg), 0)
        self.assertIn("CIR-0002", (self.root / ".ravdo-docs-budget.json").read_text())
        (self.root / "ravdo.toml").write_text('[records]\nstore = "missing-synthetic"\n')
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(docs_budget.main(config.load(self.root)), 1)
        self.assertIn("missing-synthetic", out.getvalue())

    def test_scaffold_uses_the_selected_store_without_making_markdown_directories(self):
        from ravdo import init

        cfg = config.load(self.root)
        init.scaffold_project(self.root, cfg)
        self.assertTrue((self.root / "synthetic-index.json").is_file())
        self.assertFalse((self.root / "docs/records").exists())


if __name__ == "__main__":
    unittest.main()
