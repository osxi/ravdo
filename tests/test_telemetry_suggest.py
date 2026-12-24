"""Synthetic suggestion histories, including cross-project task id collisions."""

import contextlib
import io
import os
import unittest
from unittest import mock

import support
from ravdo import config, telemetry
from ravdo.telemetry import share, store


class SuggestTest(unittest.TestCase):
    def setUp(self):
        self.root = support.mkdtemp().resolve()
        self.cfg = config.Config(
            self.root,
            config.merge(
                config.DEFAULTS,
                {
                    "project": {"name": "demo", "kind": "cli", "stack": "python-cli"},
                    "models": {"allowed": ["sonnet", "opus"], "ask_first": ["opus-high-on-size-L"]},
                },
            ),
        )
        self.db = store.Store(self.root)
        self.home = support.mkdtemp() / "user"
        patch = mock.patch.dict(os.environ, {"RAVDO_TELEMETRY_HOME": str(self.home)})
        patch.start()
        self.addCleanup(patch.stop)
        rates = mock.patch(
            "ravdo.telemetry.prices.models",
            return_value={m: {"input": 2} for m in ("sonnet", "opus", "claude-sonnet-5-5")},
        )
        rates.start()
        self.addCleanup(rates.stop)

    def history(
        self,
        model="sonnet",
        count=3,
        size="M",
        category="CORE",
        fixes=0,
        accepted=True,
        check=True,
        db=None,
        project=None,
        tokens=100,
        duration=60,
    ):
        db = db or self.db
        tags = {"project": project, "kind": "cli", "stack": "python-cli"} if project else {}
        for n in range(count):
            task = f"AB-{n}"
            prefix = f"{project}:" if project else ""
            db.append(
                store.ATTEMPTS,
                {
                    "id": f"{prefix}{model}:{n}",
                    "task": task,
                    "provider": "claude",
                    "model": model,
                    "effort": "high",
                    "size": size,
                    "category": category,
                    "duration_s": duration,
                    "tokens": {"input": tokens},
                    "tags": tags,
                    "lane": "core",
                },
            )
            for signal, value in {
                "accepted": accepted,
                "corrections": fixes,
                "check_full": check,
            }.items():
                db.append(
                    store.OUTCOMES,
                    {
                        "id": f"{prefix}{task}:{signal}",
                        "task": task,
                        "signal": signal,
                        "value": value,
                        "tags": tags,
                    },
                )

    def run_suggest(self, *args):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            rc = telemetry.main(["suggest", "--size", "M", "--category", "CORE", *args], self.cfg)
        return rc, out.getvalue(), err.getvalue()

    def test_no_history_guideline_is_allowed_and_ask_first_is_marked(self):
        rc, out, err = self.run_suggest("--size", "L")
        self.assertEqual(rc, 0, err)
        self.assertIn("no history: guideline pick", out)
        self.assertIn("opus", out)
        self.assertIn("ask-first", out)
        self.assertNotIn("haiku", out)

    def test_ranks_first_pass_before_cost_and_deduplicates_sessions(self):
        user = share.UserStore(self.home)
        self.history("sonnet", fixes=1, db=user, project="alpha", tokens=1)
        self.history("opus", db=user, project="beta", tokens=1000)
        attempt = next(iter(user.load(store.ATTEMPTS).values()))
        user.append(store.ATTEMPTS, {**attempt, "id": "extra-session"})
        rc, out, err = self.run_suggest("--scope", "user")
        self.assertEqual(rc, 0, err)
        self.assertLess(out.index("opus"), out.index("sonnet"))
        self.assertIn("user: 3 slices, 100% first pass (3 known)", out)
        self.assertIn("0% first pass", out)
        self.assertIn("check-full", out)
        self.assertIn("about $", out)

    def test_backoff_size_then_all_and_allowed_filter(self):
        self.history(category="OTHER")
        self.history("forbidden", category="CORE")
        rc, out, err = self.run_suggest()
        self.assertEqual(rc, 0, err)
        self.assertIn("cohort=size", out)
        self.assertNotIn("forbidden", out)
        self.assertIn("3 slices", out)
        rc, out, _ = self.run_suggest("--size", "L")
        self.assertEqual(rc, 0)
        self.assertIn("cohort=all", out)

    def test_user_scope_filters_tags_and_lane(self):
        user = share.UserStore(self.home)
        self.history(db=user, project="alpha")
        self.history("opus", db=user, project="beta")
        for rec in user.load(store.ATTEMPTS).values():
            if rec["model"] == "opus":
                user.append(store.ATTEMPTS, {**rec, "tags": {**rec["tags"], "stack": "other"}})
        rc, out, _ = self.run_suggest("--scope", "user", "--lane", "core")
        self.assertEqual(rc, 0)
        self.assertIn("sonnet", out)
        self.assertNotIn("opus", out)
        self.assertIn("no history: guideline pick", self.run_suggest("--lane", "docs")[1])

    def test_coordinator_slices_are_excluded_by_source(self):
        self.history(count=2)
        self.history("opus", count=3)
        for rec in self.db.load(store.ATTEMPTS).values():
            if rec["model"] == "opus":  # a record that would otherwise pass every filter
                self.db.append(store.ATTEMPTS, {**rec, "source": "coordinator"})
        out = self.run_suggest()[1]
        self.assertNotIn("opus", out)
        self.assertIn("2 slices", out)

    def test_recorded_coordinator_slices_never_become_history(self):
        for n in range(3):
            self.assertEqual(telemetry.main(["coordinator", f"AB-{n}"], self.cfg), 0)
        self.assertIn("no history: guideline pick", self.run_suggest()[1])

    def test_missing_signals_are_unknown_not_success(self):
        self.history()
        self.db.path(store.OUTCOMES).unlink()
        out = self.run_suggest()[1]
        self.assertIn("no history: guideline pick", out)

    def test_invalid_arguments_and_empty_allowed_list(self):
        for args in [("--scope", "remote"), ("--size", "XX"), ("--oops",), ("--lane",)]:
            self.assertEqual(self.run_suggest(*args)[0], 2)
        self.cfg.data["models"]["allowed"] = []
        rc, out, _ = self.run_suggest()
        self.assertEqual(rc, 0)
        self.assertIn("no allowed candidates", out)

    def test_quality_then_cost_then_wall_time_break_ties(self):
        user = share.UserStore(self.home)
        for fixes, check, tokens, duration in [
            (1, True, 1, 1),
            (0, False, 1, 1),
            (0, True, 200, 1),
            (0, True, 100, 120),
        ]:
            with self.subTest(fixes=fixes, check=check, tokens=tokens, duration=duration):
                self.history("opus", db=user, project="alpha", duration=60)
                self.history(
                    "sonnet",
                    db=user,
                    project="beta",
                    fixes=fixes,
                    check=check,
                    tokens=tokens,
                    duration=duration,
                )
                out = self.run_suggest("--scope", "user")[1]
                self.assertLess(out.index("opus"), out.index("sonnet"))

    def test_versioned_model_uses_allowed_alias_and_original_price(self):
        self.history("claude-sonnet-5-5")
        out = self.run_suggest()[1]
        self.assertRegex(out, r"claude +sonnet +high")  # the pick stays the alias
        self.assertIn("models: claude-sonnet-5-5 (3)", out)
        self.assertIn("about $", out)
        self.cfg.data["models"]["ask_first"] = ["high"]
        self.assertIn("ask-first", self.run_suggest()[1])

    def test_unknown_signals_and_cost_stay_unknown(self):
        self.history()
        for path in [self.db.path(store.OUTCOMES)]:
            rows = self.db.load(store.OUTCOMES)
            path.unlink()
            for rec in rows.values():
                if rec["signal"] == "accepted":
                    self.db.append(store.OUTCOMES, rec)
        with mock.patch("ravdo.telemetry.prices.models", return_value={}):
            out = self.run_suggest()[1]
        self.assertIn("unknown first pass", out)
        self.assertIn("unknown check-full", out)
        self.assertIn("unknown cost", out)

    def test_the_versions_behind_one_alias_are_named_with_their_slices(self):
        self.history("claude-sonnet-5-5")
        attempts = list(self.db.load(store.ATTEMPTS).values())
        self.db.append(store.ATTEMPTS, {**attempts[0], "model": "claude-sonnet-4-9"})
        self.db.append(store.ATTEMPTS, {**attempts[1], "id": "second-session"})
        self.assertIn("models: claude-sonnet-5-5 (2), claude-sonnet-4-9 (1)", self.run_suggest()[1])

    def test_unpriced_slices_do_not_hide_the_cost_of_the_priced_ones(self):
        self.history("claude-sonnet-5-5", tokens=1_000_000)
        attempts = list(self.db.load(store.ATTEMPTS).values())
        self.db.append(store.ATTEMPTS, {**attempts[0], "model": "claude-sonnet-4-9"})
        out = self.run_suggest()[1]
        self.assertIn("about $2.00 API-equivalent (2 of 3 slices priced)", out)
        attempts[1].pop("tokens")
        self.db.append(store.ATTEMPTS, attempts[1])
        self.assertIn("(1 of 3 slices priced)", self.run_suggest()[1])

    def count_failures(self, *counts):
        for n, count in enumerate(counts):
            self.db.append(
                store.OUTCOMES,
                {
                    "id": f"AB-{n}:check_failures",
                    "task": f"AB-{n}",
                    "signal": "check_failures",
                    "value": count,
                },
            )

    def test_failed_full_checks_are_shown_beside_the_final_pass(self):
        self.history()
        self.count_failures(2, 0)
        out = self.run_suggest()[1]
        self.assertIn("100% check-full (3 known)", out)
        self.assertIn("failed check-full in 1 of 2 counted slices", out)

    def test_an_old_failed_verdict_without_a_count_is_a_failure(self):
        self.history(check=False)
        self.assertIn("failed check-full in 3 of 3 counted slices", self.run_suggest()[1])

    def test_slices_without_a_failure_count_are_not_called_clean(self):
        self.history()
        self.assertIn("check-full failures not recorded", self.run_suggest()[1])

    def test_missing_token_counts_are_not_free(self):
        self.history()
        for rec in self.db.load(store.ATTEMPTS).values():
            rec.pop("tokens")
            self.db.append(store.ATTEMPTS, rec)
        self.assertIn("unknown cost", self.run_suggest()[1])

    def test_corrections_break_equal_first_pass_rates(self):
        user = share.UserStore(self.home)
        self.history("opus", db=user, project="alpha", accepted=False, fixes=1)
        self.history("sonnet", db=user, project="beta", accepted=False, fixes=2, tokens=1)
        out = self.run_suggest("--scope", "user")[1]
        self.assertLess(out.index("opus"), out.index("sonnet"))

    def test_harvest_metadata_includes_board_lane(self):
        from ravdo.telemetry import settings

        with mock.patch("ravdo.telemetry.settings.board_backend.for_root") as backend:
            backend.return_value.call.return_value = {
                "task": {"title": "[EN-001] Synthetic", "size": "M", "lane": "core"}
            }
            self.assertEqual(settings.load(self.cfg).task_meta("AB-1")["lane"], "core")


if __name__ == "__main__":
    unittest.main()
