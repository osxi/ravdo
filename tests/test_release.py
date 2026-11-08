"""Release planning and publication share one profile with an explicit authorization gate."""

import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import support
from ravdo import adapter, config, dispatch, doctor, release, release_conformance

FIXTURE = support.REPO / "tests/fixtures/ravdo-release-synthetic"


class ReleaseTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name).resolve()
        (self.root / ".ravdo").mkdir()
        self.cfg = config.Config(
            self.root, config.merge(config.DEFAULTS, {"project": {"name": "synthetic"}})
        )

    def select(self, value):
        self.cfg.data["release"] = {"adapter": value}
        return release.resolve(self.cfg)

    def command(self, *args):
        with (
            contextlib.redirect_stdout(io.StringIO()) as out,
            contextlib.redirect_stderr(io.StringIO()) as err,
        ):
            rc = dispatch.dispatch("release", list(args), self.cfg)
        return rc, out.getvalue(), err.getvalue()

    def test_default_is_read_only_even_with_authorization(self):
        selected = release.resolve(self.cfg)
        before = adapter_conformance_tree(self.root)
        plan = selected.call("plan", payload={"version": "v1.2.3", "target": "local"})["plan"]
        self.assertEqual(plan["version"], "v1.2.3")
        self.assertTrue(plan["actions"])
        with self.assertRaisesRegex(adapter.AdapterError, "plan-only"):
            selected.call("publish", payload={"plan": plan, "authorized": True})
        self.assertEqual(adapter_conformance_tree(self.root), before)

    def test_cli_submits_the_exact_reviewed_plan_and_requires_authorization(self):
        self.select(str(FIXTURE))
        rc, out, err = self.command("plan", "v1.2.3", "synthetic://local")
        self.assertEqual(rc, 0, err)
        plan = json.loads(out)
        plan["actions"].append("Reviewed synthetic action; $literal 'quotes' ✓")
        path = self.root / "approved.json"
        path.write_text(json.dumps(plan))
        rc, _, err = self.command("publish", str(path))
        self.assertEqual(rc, 2)
        self.assertIn("--authorize-publish", err)
        self.assertFalse((self.root / "synthetic-publications.jsonl").exists())
        rc, out, err = self.command("publish", str(path), "--authorize-publish")
        self.assertEqual(rc, 0, err)
        self.assertIs(json.loads(out)["published"], True)
        receipts = (self.root / "synthetic-publications.jsonl").read_text().splitlines()
        self.assertEqual([json.loads(line) for line in receipts], [plan])

    def test_host_refuses_missing_false_and_nonboolean_authorization_before_any_call(self):
        selected = self.select(str(FIXTURE))
        plan = {"version": "v1", "target": "synthetic://local", "actions": ["synthetic"]}
        for value in (None, False, "true", 1):
            with (
                self.subTest(value=value),
                patch.object(selected, "exchange") as exchange,
                self.assertRaisesRegex(adapter.AdapterError, "explicit human authorization"),
            ):
                selected.call("publish", payload={"plan": plan, "authorized": value})
            exchange.assert_not_called()

    def test_invalid_requests_never_reach_adapter(self):
        selected = self.select(str(FIXTURE))
        for verb, payload in (
            ("plan", {"version": "", "target": "synthetic://local"}),
            ("plan", {"version": "v1", "target": " "}),
            ("plan", []),
            ("publish", {"plan": {}, "authorized": True}),
        ):
            with patch.object(selected, "exchange") as exchange:
                with self.assertRaises(adapter.AdapterError):
                    selected.call(verb, payload=payload)
            exchange.assert_not_called()

    def test_capability_contract_is_enforced_before_planning(self):
        selected = self.select(str(FIXTURE))
        good = {"protocol": 1, "name": "synthetic", "verbs": list(release.VERBS), "publishes": True}
        for change in (
            {"protocol": 2},
            {"verbs": ["capabilities", "plan"]},
            {"publishes": 1},
            {"publishes": None},
        ):
            selected._capabilities = None
            with patch.object(
                selected, "exchange", return_value=(0, {**good, **change})
            ) as exchange:
                with self.assertRaises(adapter.AdapterError):
                    selected.call("plan", payload={"version": "v1", "target": "local"})
            self.assertEqual(exchange.call_count, 1)
        selected._capabilities = None
        good.pop("publishes")
        with patch.object(selected, "exchange", return_value=(0, good)):
            with self.assertRaisesRegex(adapter.AdapterError, "publishes must be boolean"):
                selected.capabilities()

    def test_publish_failure_is_visible_and_never_retried(self):
        selected = self.select(str(FIXTURE))
        selected.capabilities()
        plan = {"version": "v1", "target": "synthetic://local", "actions": ["synthetic"]}
        with patch.object(
            selected, "exchange", return_value=(1, {"error": "synthetic failure"})
        ) as exchange:
            with self.assertRaisesRegex(adapter.AdapterError, "synthetic failure"):
                selected.call("publish", payload={"plan": plan, "authorized": True})
        exchange.assert_called_once()

    def test_invalid_plan_and_result_shapes_are_rejected(self):
        selected = self.select(str(FIXTURE))
        selected.capabilities()
        req = {"version": "v1", "target": "synthetic://local"}
        plan = {**req, "actions": ["synthetic"]}
        for result in (
            {},
            {"plan": {**plan, "version": "other"}},
            {"plan": {**plan, "target": "other"}},
            {"plan": {**plan, "actions": []}},
            {"plan": {**plan, "actions": [1]}},
        ):
            with patch.object(selected, "exchange", return_value=(0, result)):
                with self.assertRaises(adapter.AdapterError):
                    selected.call("plan", payload=req)
        good = {**req, "published": True, "summary": "synthetic receipt"}
        for change in (
            {"version": "other"},
            {"target": "other"},
            {"published": 1},
            {"published": False},
            {"summary": ""},
        ):
            with patch.object(selected, "exchange", return_value=(0, {**good, **change})):
                with self.assertRaises(adapter.AdapterError):
                    selected.call("publish", payload={"plan": plan, "authorized": True})
        with patch.object(selected, "exchange", return_value=(0, {**good, "future": 1})):
            self.assertTrue(selected.call("publish", payload={"plan": plan, "authorized": True}))

    def test_selection_missing_and_project_override_do_not_fall_back(self):
        with self.assertRaisesRegex(adapter.AdapterError, "no ravdo-release-missing"):
            self.select("missing")
        plugin = self.root / ".ravdo-plugins/ravdo-release-local"
        plugin.parent.mkdir()
        plugin.write_text(FIXTURE.read_text())
        plugin.chmod(0o755)
        selected = self.select("local")
        self.assertEqual(selected.path, plugin)
        self.assertFalse(selected.in_process)

    def test_doctor_reports_selected_default_byo_and_missing_without_calls(self):
        for value in ("local", str(FIXTURE), "missing"):
            self.cfg.data["release"] = {"adapter": value}
            with (
                patch.object(adapter.Adapter, "call", side_effect=AssertionError("adapter called")),
                contextlib.redirect_stdout(io.StringIO()) as out,
            ):
                rc = doctor.main(self.cfg)
            self.assertEqual(rc, int(value == "missing"), out.getvalue())
            self.assertIn(f"release/publish: {value}", out.getvalue())

    def test_bundled_and_independent_byo_pass_reusable_suite(self):
        from ravdo import adapter_conformance

        in_process = adapter_conformance.Suite(release.resolve(self.cfg))
        release_conformance.checks(in_process)
        self.assertEqual([r for r in in_process.results if not r[1]], [])
        for spec in ("local", str(FIXTURE)):
            with self.subTest(spec=spec):
                results = release_conformance.run(spec, self.cfg)
                self.assertEqual([r for r in results if not r[1]], [])
                self.assertGreaterEqual(len(results), 8)

    def test_suite_detects_adapter_that_ignores_authorization(self):
        broken = self.root / "broken"
        broken.write_text(
            FIXTURE.read_text().replace('payload.get("authorized") is not True', "False")
        )
        broken.chmod(0o755)
        failed = {name for name, ok, _ in release_conformance.run(str(broken), self.cfg) if not ok}
        self.assertIn("unauthorized publish changes nothing", failed)

    def test_suite_detects_a_publisher_with_an_invalid_result(self):
        broken = self.root / "broken"
        broken.write_text(FIXTURE.read_text().replace('"published": True', '"published": False'))
        broken.chmod(0o755)
        failed = {name for name, ok, _ in release_conformance.run(str(broken), self.cfg) if not ok}
        self.assertIn("authorized publication or plan-only refusal", failed)


def adapter_conformance_tree(root):
    from ravdo.adapter_conformance import tree

    return tree(root)
