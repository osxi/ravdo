"""Report by role and date window, with plan quota, and no silently ignored option (RV-83)."""

import json
import shutil
import unittest
from pathlib import Path

import support
from ravdo import config
from ravdo.telemetry import sources, store
from test_telemetry import git, make_project, run, write

DAY = "2026-10-05T10:00:00Z"


def codex_log(base: Path, name: str, cwd: str, branch: str, limits: list, day: str = DAY) -> None:
    """A synthetic Codex session with one token_count event per entry of `limits`."""
    events = [
        {
            "timestamp": day,
            "type": "event_msg",
            "payload": {"type": "token_count", "info": None, "rate_limits": entry},
        }
        for entry in limits
    ]
    meta = {
        "timestamp": day,
        "type": "session_meta",
        "payload": {"cwd": cwd, "git": {"branch": branch}},
    }
    write(base / "2026/10/05" / f"rollout-{name}.jsonl", [meta, *events])


def window(used, minutes=300) -> dict:
    return {"used_percent": used, "window_minutes": minutes, "resets_in_seconds": 60}


class Base(unittest.TestCase):
    def setUp(self):
        self.cfg = make_project()
        self.claude = support.mkdtemp()
        self.codex = support.mkdtemp()
        self.db = store.Store(self.cfg.root)

    def harvest(self, cfg=None):
        rc, _, _ = run(cfg or self.cfg, ["harvest", "--all"], claude=self.claude, codex=self.codex)
        self.assertEqual(rc, 0)
        return list(self.db.load(store.ATTEMPTS).values())

    def add(self, ident: str, **fields):
        rec = {"id": ident, "provider": "synthetic", "started": DAY, "tokens": {}, **fields}
        self.db.append(store.ATTEMPTS, rec)

    def report(self, *args) -> dict:
        rc, out, err = run(self.cfg, ["report", "--json", *args])
        self.assertEqual((rc, err), (0, ""))
        return json.loads(out)

    def count(self, *args) -> int:
        return sum(r["attempts"] for r in self.report(*args)["provider"])


class RoleTagTest(Base):
    def worktree(self, path: Path) -> Path:
        self.addCleanup(shutil.rmtree, path, True)
        git(self.cfg.root, "worktree", "add", "-q", str(path), "feat/ab-7-thing")
        return path

    def role_of(self, cwd: Path, branch: str, cfg=None) -> str:
        codex_log(self.codex, "one", str(cwd), branch, [])
        (rec,) = self.harvest(cfg)
        return rec["role"]

    def test_a_session_in_the_main_checkout_is_a_planner(self):
        self.assertEqual(self.role_of(self.cfg.root / "src", "main"), "planner")

    def test_a_session_in_a_task_worktree_is_a_worker(self):
        wt = self.worktree(self.cfg.root.parent / (self.cfg.root.name + "-wt"))
        self.assertEqual(self.role_of(wt, "feat/ab-7-thing"), "worker")

    def test_a_worktree_inside_the_main_checkout_is_a_worker(self):
        wt = self.worktree(self.cfg.root / "trees/ab-7")
        self.assertEqual(self.role_of(wt / "src", "feat/ab-7-thing"), "worker")

    def test_a_removed_worktree_session_is_a_worker(self):
        gone = self.cfg.root / "trees" / self.cfg.root.name / "gone"  # never created
        self.assertEqual(self.role_of(gone, "feat/ab-7-thing"), "worker")

    def test_harvest_run_from_a_worktree_still_knows_the_main_checkout(self):
        wt = self.worktree(self.cfg.root.parent / (self.cfg.root.name + "-wt"))
        cfg = config.load(wt)
        self.db = store.Store(wt)
        self.assertEqual(self.role_of(self.cfg.root, "main", cfg), "planner")


class RoleAndDateFilterTest(Base):
    def setUp(self):
        super().setUp()
        self.add("w", role="worker")
        self.add("p", role="planner", provider="boss")
        self.add("legacy")

    def test_default_and_worker_leave_planners_out_and_count_untagged_records(self):
        self.assertEqual(self.count(), 2)
        self.assertEqual(self.count("--role", "worker"), 2)

    def test_role_planner_and_all_select_by_role(self):
        self.assertEqual(self.count("--role", "planner"), 1)
        self.assertEqual(self.count("--role", "all"), 3)
        self.assertEqual(self.report("--role", "planner")["model"][0]["attempts"], 1)

    def test_since_keeps_that_day_and_later_and_drops_undated_records(self):
        self.add("before", started="2026-10-04T23:59:59Z")
        self.add("undated", started="")
        self.assertEqual(self.count(), 4)
        self.assertEqual(self.count("--since", "2026-10-05"), 2)
        self.assertEqual(self.count("--since", "2026-10-06"), 0)

    def test_since_filters_the_timing_section_too(self):
        for name, at in (("old", "2026-10-04T00:00:00Z"), ("new", DAY)):
            rec = {"id": name, "name": name, "seconds": 1, "ok": True, "at": at}
            self.db.append(store.TIMINGS, rec)
        rows = self.report("--since", "2026-10-05")["timing"]
        self.assertEqual([r["run"] for r in rows], ["new"])


class OptionTest(Base):
    def test_bad_options_print_a_usage_line_and_fail(self):
        for bad in (
            ["--nope"],
            ["--sinc", "2026-10-05"],
            ["extra"],
            ["--json", "extra"],
            ["--since"],
            ["--since", "yesterday"],
            ["--since", "20261005"],
            ["--since", "2026-13-01"],
            ["--since", "2026-10-05T00:00:00Z"],
            ["--since=2026-10-05"],
            ["--role"],
            ["--role", "boss"],
            ["--role", "all", "--role", "worker"],
            ["--by"],
            ["--by", "nope"],
            ["--by", "--json"],
        ):
            with self.subTest(bad=bad):
                rc, out, err = run(self.cfg, ["report", *bad])
                self.assertEqual((rc, out), (2, ""))
                self.assertIn("usage: ravdo telemetry report", err)


class QuotaTest(Base):
    def test_codex_keeps_the_peak_per_window_and_ignores_unusable_limits(self):
        codex_log(
            self.codex,
            "q",
            str(self.cfg.root),
            "main",
            [
                None,
                "junk",
                {"primary": window(12.5), "secondary": window(3, 10080), "plan_type": "secret"},
                {"primary": window(40.0), "secondary": None},
                {"primary": window(True), "secondary": window(-1, 10080)},
                {"primary": {"used_percent": 99}, "secondary": window(float("nan"), 10080)},
            ],
        )
        sess = sources.parse_codex(next(self.codex.glob("**/*.jsonl")))
        self.assertEqual(sess.quota, {300: 40.0, 10080: 3})
        (rec,) = self.harvest()
        self.assertEqual(
            rec["quota"],
            [
                {"window_minutes": 300, "used_percent": 40.0},
                {"window_minutes": 10080, "used_percent": 3},
            ],
        )
        self.assertNotIn("secret", self.db.path(store.ATTEMPTS).read_text())

    def test_report_shows_the_peak_per_window_never_a_sum_and_apart_from_cost(self):
        without = {"provider": "codex", "model": "synthetic", "tokens": {"input": 1}}
        self.add("a", **without)
        cost = self.report()["provider"][0]["cost_usd"]
        self.add("a", **without, quota=[{"window_minutes": 300, "used_percent": 60.0}])
        self.add("b", **without, quota=[{"window_minutes": 300, "used_percent": 70.0}])
        data = self.report()
        self.assertEqual(
            data["quota"],
            [
                {
                    "provider": "codex",
                    "window_minutes": 300,
                    "attempts": 2,
                    "peak_used_percent": 70.0,
                }
            ],
        )
        self.assertEqual(data["provider"][0]["cost_usd"], cost)
        self.assertNotIn("quota", "".join(data["provider"][0]))
        self.assertIn("== quota", run(self.cfg, ["report"])[1])

    def test_quota_follows_the_filters_and_is_absent_without_data(self):
        self.add("p", role="planner", quota=[{"window_minutes": 300, "used_percent": 5}])
        self.assertNotIn("quota", self.report())
        self.assertIn("quota", self.report("--role", "planner"))
        self.assertNotIn("quota", self.report("--role", "all", "--since", "2026-10-06"))
        self.assertNotIn("== quota", run(self.cfg, ["report"])[1])


if __name__ == "__main__":
    unittest.main()
