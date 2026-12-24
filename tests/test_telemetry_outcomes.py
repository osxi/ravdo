"""Outcome signals and flags, and outcomes derived from git at harvest time (RV-82)."""

import subprocess
import unittest
from unittest import mock

import support  # noqa: F401
from ravdo import config, telemetry
from ravdo.telemetry import report, store
from test_telemetry import git, make_project, run


def outcomes(db) -> dict:
    return db.load(store.OUTCOMES)


class OutcomeSignalsTest(unittest.TestCase):
    def setUp(self):
        self.cfg = make_project()
        self.db = store.Store(self.cfg.root)

    def ok(self, *args):
        rc, _, err = run(self.cfg, ["outcome", "AB-7", *args])
        self.assertEqual(rc, 0, err)

    def bad(self, *args):
        with self.subTest(args=args):
            self.assertEqual(run(self.cfg, ["outcome", "AB-7", *args])[0], 2)

    def test_new_signals_validate_their_values(self):
        self.ok("handoff_complete", "yes")
        self.ok("human_intervention", "false")
        self.ok("merged", "ABCDEF1234567")
        self.assertEqual(
            report.fold_outcomes(self.db)["AB-7"],
            {"handoff_complete": True, "human_intervention": False, "merged": "abcdef1234567"},
        )
        self.bad("handoff_complete", "maybe")
        self.bad("human_intervention", "2")
        self.bad("merged", "xyz1234")
        self.bad("merged", "abc12")
        self.bad("merged", "a" * 41)

    def test_manual_records_carry_source_coordinator_and_the_latest_wins(self):
        self.ok("check_full", "false", "--jobs", "lint,test", "--attempt", "1")
        self.ok("check_full", "true", "--attempt", "2", "--note", "flaky timing fixed")
        rec = outcomes(self.db)["AB-7:check_full"]
        self.assertEqual(
            {k: rec.get(k) for k in ("value", "source", "attempt", "note", "jobs")},
            {
                "value": True,
                "source": "coordinator",
                "attempt": 2,
                "note": "flaky timing fixed",
                "jobs": None,
            },
        )

    def folded(self):
        return report.fold_outcomes(self.db)["AB-7"]

    def test_failed_full_checks_are_counted_and_outlive_the_pass(self):
        self.ok("check_full", "false")
        self.ok("check_full", "false", "--jobs", "test")
        self.ok("check_full", "true")
        self.assertEqual(self.folded(), {"check_full": True, "check_failures": 2})
        self.assertEqual(outcomes(self.db)["AB-7:check_failures"]["source"], "auto")

    def test_a_hand_set_failure_count_is_kept(self):
        self.ok("check_failures", "1")
        self.ok("check_full", "false")
        self.assertEqual(self.folded()["check_failures"], 1)

    def test_a_pass_alone_does_not_claim_that_nothing_failed_before(self):
        self.ok("check_full", "true")
        self.assertEqual(self.folded(), {"check_full": True})

    def test_correction_rounds_are_counted_until_the_coordinator_records_a_number(self):
        telemetry.start_counts(self.cfg, "AB-7")
        self.assertEqual(self.folded(), {"corrections": 0, "check_failures": 0})
        telemetry.count(self.cfg, "AB-7", "corrections")
        telemetry.count(self.cfg, "AB-7", "corrections")
        telemetry.start_counts(self.cfg, "AB-7")  # a second part of the same task
        self.assertEqual(self.folded()["corrections"], 2)
        self.ok("corrections", "1")
        telemetry.count(self.cfg, "AB-7", "corrections")
        self.assertEqual(self.folded()["corrections"], 1)

    def test_failed_jobs_are_stored_as_labels(self):
        self.ok("check_full", "false", "--jobs", "lint, test")
        self.assertEqual(outcomes(self.db)["AB-7:check_full"]["jobs"], ["lint", "test"])

    def test_flags_are_validated(self):
        self.bad("check_full", "true", "--jobs", "lint")
        self.bad("accepted", "false", "--jobs", "lint")
        self.bad("check_full", "false", "--jobs", "../etc")
        self.bad("check_full", "false", "--jobs", "")
        self.bad("accepted", "true", "--attempt", "0")
        self.bad("accepted", "true", "--attempt", "x")
        self.bad("accepted", "true", "--note", "see /tmp/log")
        self.bad("accepted", "true", "--note", "ask someone@example.com")  # privacy-ok
        self.bad("accepted", "true", "--note", "x" * 201)
        self.bad("accepted", "true", "--note")
        self.bad("accepted", "true", "--oops", "1")
        self.bad("accepted", "true", "--attempt", "1", "--attempt", "2")
        self.assertFalse(self.db.path(store.OUTCOMES).exists())


class BaseBranchTest(unittest.TestCase):
    """RV-384: telemetry reads the branch the project merges to."""

    def setUp(self):
        self.cfg = make_project()
        root = self.cfg.root
        git(
            root,
            "merge",
            "-q",
            "--no-ff",
            "-m",
            "Merge branch 'feat/ab-7-thing'",
            "feat/ab-7-thing",
        )
        git(root, "branch", "-m", "main", "master")
        self.db = store.Store(root)
        self.db.append(store.ATTEMPTS, {"id": "claude:x", "kind": "attempt", "task": "AB-7"})

    def configure(self, extra):
        path = self.cfg.root / "ravdo.toml"
        path.write_text(path.read_text() + extra)
        self.cfg = config.load(self.cfg.root)

    def harvest(self):
        empty = support.mkdtemp()
        rc, _, err = run(self.cfg, ["harvest", "AB-7"], claude=empty, codex=empty)
        self.assertEqual(rc, 0, err)
        return report.fold_outcomes(self.db).get("AB-7", {}), err

    def test_the_policy_base_branch_is_the_default(self):
        self.configure('[policy]\nbase_branch = "master"\n')
        folded, err = self.harvest()
        self.assertIs(folded.get("accepted"), True)
        self.assertIn("merged", folded)
        self.assertEqual(err, "")

    def test_without_either_key_the_repository_default_is_used(self):
        folded, _ = self.harvest()
        self.assertIn("merged", folded)

    def test_an_explicit_telemetry_base_branch_wins(self):
        git(self.cfg.root, "branch", "main", "master^1")  # main never got the merge
        self.configure('[policy]\nbase_branch = "master"\n[telemetry]\nbase_branch = "main"\n')
        folded, err = self.harvest()
        self.assertEqual((folded, err), ({}, ""))

    def test_a_branch_git_does_not_know_is_reported(self):
        self.configure('[telemetry]\nbase_branch = "nope"\n')
        folded, err = self.harvest()
        self.assertEqual(folded, {})
        self.assertIn("'nope'", err)
        self.assertIn("base_branch", err)

    def test_an_undetectable_base_branch_breaks_no_other_command(self):
        failed = RuntimeError("cannot detect the default branch")
        with mock.patch.object(config, "default_branch", side_effect=failed):
            telemetry.record_timing(self.cfg, "lint", 1.0, True)
            self.assertEqual(len(self.db.load(store.TIMINGS)), 1)
            self.assertEqual(run(self.cfg, ["outcome", "AB-7", "accepted", "true"])[0], 0)
            _, err = self.harvest()
        self.assertIn("no base branch", err)


class DerivedOutcomesTest(unittest.TestCase):
    """A scratch repo: AB-7 merged with --no-ff, then fixes and decoys on main."""

    def setUp(self):
        self.cfg = make_project()
        self.db = store.Store(self.cfg.root)
        root = self.cfg.root
        git(root, "checkout", "-q", "feat/ab-7-thing")
        (root / "src/extra.py").write_text("z\n")
        git(root, "add", "-A")
        git(root, "commit", "-qm", "Fix AB-7 typo before the merge")
        git(root, "checkout", "-q", "main")
        git(root, "commit", "-q", "--allow-empty", "-m", "Unrelated work on main")
        git(root, "checkout", "-q", "feat/ab-7-thing")  # a worker's own merge stays off main's line
        git(
            root, "merge", "-q", "--no-ff", "-m", "Merge branch 'main' into feat/ab-7-thing", "main"
        )
        git(root, "checkout", "-q", "main")
        git(
            root,
            "merge",
            "-q",
            "--no-ff",
            "-m",
            "Merge branch 'feat/ab-7-thing'",
            "feat/ab-7-thing",
        )
        self.merge = self.sha("HEAD")
        for subject in ("Record AB-7: board", "Fix AB-70 parser", "Fix AB-7 crash after merge"):
            git(root, "commit", "-q", "--allow-empty", "-m", subject)

    def sha(self, ref):
        return subprocess.run(
            ["git", "-C", str(self.cfg.root), "rev-parse", ref],
            capture_output=True,
            text=True,
            check=True,
        ).stdout.strip()

    def harvest(self, arg="AB-7"):
        empty = support.mkdtemp()  # no session logs at all: the worktree is long gone
        return run(self.cfg, ["harvest", arg], claude=empty, codex=empty)

    def test_harvest_derives_merged_shape_and_post_merge_fixes_without_sessions(self):
        self.assertEqual(self.harvest()[0], 0)
        folded = report.fold_outcomes(self.db)["AB-7"]
        self.assertEqual(folded["merged"], self.merge)
        self.assertEqual(folded["post_merge_fixes"], 1)
        self.assertIs(folded["regression"], True)
        self.assertEqual(folded["merge_subsystems"], ["lib"])
        self.assertEqual(folded["merge_hotspots"], 1)
        self.assertIs(folded["accepted"], True)
        for rec in outcomes(self.db).values():
            self.assertEqual(rec["source"], "auto")

    def test_no_fix_after_merge_means_no_regression(self):
        git(self.cfg.root, "reset", "-q", "--hard", self.merge)
        self.harvest()
        folded = report.fold_outcomes(self.db)["AB-7"]
        self.assertEqual((folded["post_merge_fixes"], folded["regression"]), (0, False))

    def test_unmerged_task_gets_no_derived_regression(self):
        git(self.cfg.root, "reset", "-q", "--hard", "HEAD~3^1")
        self.harvest()
        self.assertEqual(report.fold_outcomes(self.db).get("AB-7", {}), {})

    def test_harvest_twice_writes_nothing_new(self):
        self.harvest()
        before = self.db.path(store.OUTCOMES).read_text()
        self.harvest()
        self.assertEqual(self.db.path(store.OUTCOMES).read_text(), before)

    def test_derived_records_never_replace_coordinator_records(self):
        run(self.cfg, ["outcome", "AB-7", "regression", "false"])
        run(self.cfg, ["outcome", "AB-7", "merged", "1234567"])
        run(self.cfg, ["outcome", "AB-7", "accepted", "false"])
        self.harvest()
        folded = report.fold_outcomes(self.db)["AB-7"]
        self.assertEqual(
            (folded["regression"], folded["merged"], folded["accepted"]),
            (False, "1234567", False),
        )
        self.assertEqual(folded["post_merge_fixes"], 1)

    def test_legacy_manual_source_is_kept_and_legacy_git_source_is_updated(self):
        self.db.append(
            store.OUTCOMES,
            {
                "id": "AB-7:merged",
                "kind": "outcome",
                "task": "AB-7",
                "signal": "merged",
                "value": "7654321",
                "source": "manual",
                "at": "2026-01-01T00:00:00Z",
            },
        )
        self.db.append(
            store.OUTCOMES,
            {
                "id": "AB-7:regression",
                "kind": "outcome",
                "task": "AB-7",
                "signal": "regression",
                "value": False,
                "source": "git",
                "at": "2026-01-01T00:00:00Z",
            },
        )
        self.harvest()
        folded = report.fold_outcomes(self.db)["AB-7"]
        self.assertEqual((folded["merged"], folded["regression"]), ("7654321", True))

    def test_all_derives_for_tasks_already_in_the_store(self):
        self.db.append(store.ATTEMPTS, {"id": "claude:x", "kind": "attempt", "task": "AB-7"})
        self.harvest("--all")
        self.assertEqual(report.fold_outcomes(self.db)["AB-7"]["merged"], self.merge)

    def fix_again(self):
        git(self.cfg.root, "commit", "-q", "--allow-empty", "-m", "Fix AB-7 again, much later")

    def test_harvesting_another_task_refreshes_an_older_task_with_stored_attempts(self):
        self.db.append(store.ATTEMPTS, {"id": "claude:x", "kind": "attempt", "task": "AB-7"})
        self.harvest("AB-8")
        folded = report.fold_outcomes(self.db)["AB-7"]
        self.assertEqual((folded["merged"], folded["post_merge_fixes"]), (self.merge, 1))

    def test_a_later_fix_updates_a_task_stored_with_outcomes_only(self):
        self.harvest()  # no session logs: AB-7 gets outcomes and no attempt
        self.assertEqual(self.db.load(store.ATTEMPTS), {})
        self.fix_again()
        self.harvest("AB-8")
        folded = report.fold_outcomes(self.db)["AB-7"]
        self.assertEqual((folded["post_merge_fixes"], folded["regression"]), (2, True))

    def test_derived_records_hold_no_paths(self):
        self.harvest()
        text = self.db.path(store.OUTCOMES).read_text()
        for forbidden in ("src/", "big.py", "extra.py", str(self.cfg.root), "feat/"):
            self.assertNotIn(forbidden, text)


if __name__ == "__main__":
    unittest.main()
