"""RV-30: an attempt's wall time splits into model, check/test, other tools and idle."""

import json
import unittest
from datetime import UTC, datetime, timedelta
from pathlib import Path

import support  # noqa: F401
from ravdo.telemetry import sources, store, timesplit
from test_telemetry import make_project, run

T0 = datetime(2026, 10, 1, 10, 0, 0, tzinfo=UTC)


def at(secs: float) -> str:
    return (T0 + timedelta(seconds=secs)).strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z"


def write(path: Path, lines: list[dict]) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(json.dumps(x) for x in lines) + "\n")
    return path


def prompt(secs, cwd="/synthetic/demo", branch="feat/ab-7-thing"):
    return {
        "type": "user",
        "cwd": cwd,
        "gitBranch": branch,
        "timestamp": at(secs),
        "message": {"role": "user", "content": "synthetic prompt"},
    }


def assistant(secs, *calls, mid="m"):
    content = [{"type": "tool_use", "id": c, "name": "Bash", "input": {}} for c in calls]
    return {
        "type": "assistant",
        "timestamp": at(secs),
        "message": {
            "id": mid,
            "role": "assistant",
            "model": "claude-sonnet-5-5",
            "content": content,
        },
    }


def result(secs, call):
    return {
        "type": "user",
        "timestamp": at(secs),
        "toolUseResult": {"stdout": "synthetic"},
        "message": {"role": "user", "content": [{"type": "tool_result", "tool_use_id": call}]},
    }


def system(secs):
    return {"type": "system", "subtype": "away_summary", "timestamp": at(secs)}


def meta(secs):
    return {**prompt(secs), "isMeta": True}


def idle_tail_log(path: Path, cwd="/synthetic/demo") -> Path:
    """Work 0-90s (parallel calls, one without a result), idle to 4000s, resume, idle tail."""
    return write(
        path,
        [
            prompt(0, cwd),
            assistant(10, "toolu_synthetic_a", "toolu_synthetic_b", mid="m1"),
            assistant(10, "toolu_synthetic_a", "toolu_synthetic_b", mid="m1"),  # duplicate line
            result(40, "toolu_synthetic_b"),
            result(70, "toolu_synthetic_a"),
            assistant(80, "toolu_synthetic_c", mid="m2"),  # never gets a result
            assistant(90, mid="m3"),
            system(600),
            meta(1800),
            system(3600),
            {"type": "cost-state", "totalAPIDuration": 45000, "totalDuration": 7200000},
            prompt(4000, cwd),
            assistant(4020, mid="m4"),
            system(7200),
        ],
    )


def check_run(start: float, secs: float) -> tuple[float, float]:
    return (T0.timestamp() + start, T0.timestamp() + start + secs)


class SplitTest(unittest.TestCase):
    def setUp(self):
        self.dir = support.mkdtemp()

    def claude(self):
        return sources.parse_claude(idle_tail_log(self.dir / "proj" / "s.jsonl"))

    def test_idle_tail_and_resume_gap_are_idle_and_parallel_calls_count_once(self):
        split = timesplit.split(self.claude(), [check_run(35, 30)])
        self.assertEqual(split["wall_s"], 7200)
        self.assertEqual(split["duration_s"], 110)  # 0-90 and 4000-4020
        self.assertEqual(
            split["time"], {"model_s": 40, "check_s": 30, "tools_s": 40, "idle_s": 7090}
        )
        self.assertEqual(sum(split["time"].values()), split["wall_s"])
        self.assertEqual(split["active_s"], 45)

    def test_a_check_run_outside_this_sessions_tool_calls_counts_nothing(self):
        split = timesplit.split(self.claude(), [check_run(1000, 60), check_run(5000, 10)])
        self.assertEqual(split["time"]["check_s"], 0)
        self.assertEqual(split["time"]["tools_s"], 70)

    def test_a_call_without_a_result_ends_at_the_next_logged_event(self):
        log = [prompt(0), assistant(5, "toolu_synthetic_x"), system(900), prompt(1000)]
        sess = sources.parse_claude(write(self.dir / "p" / "x.jsonl", log))
        split = timesplit.split(sess, [])
        # The open call ends at the system line, but that line is not work: the turn ends at 5s.
        self.assertEqual(split["time"], {"model_s": 5, "check_s": 0, "tools_s": 0, "idle_s": 995})
        self.assertNotIn("active_s", split)

    def test_codex_calls_pair_by_call_id_and_turns_start_at_turn_context(self):
        def line(secs, kind, **payload):
            return {"timestamp": at(secs), "type": kind, "payload": payload}

        log = [
            line(0, "session_meta", cwd="/synthetic/demo"),
            line(5, "turn_context", model="gpt-5-codex"),
            line(10, "response_item", type="function_call", call_id="call_synthetic_1"),
            line(50, "response_item", type="function_call_output", call_id="call_synthetic_1"),
            line(55, "response_item", type="custom_tool_call", call_id="call_synthetic_2"),
            line(60, "response_item", type="custom_tool_call_output", call_id="call_synthetic_2"),
            line(75, "event_msg", type="token_count"),
            line(2000, "turn_context", model="gpt-5-codex"),
            line(2010, "response_item", type="message"),
        ]
        sess = sources.parse_codex(write(self.dir / "c" / "rollout-x.jsonl", log))
        split = timesplit.split(sess, [check_run(20, 10)])
        self.assertEqual(split["duration_s"], 80)
        self.assertEqual(
            split["time"], {"model_s": 35, "check_s": 10, "tools_s": 35, "idle_s": 1930}
        )
        self.assertNotIn("active_s", split)

    def test_runs_come_from_the_tasks_timings_as_intervals_ending_at_their_time(self):
        timings = {
            "a": {"task": "AB-7", "seconds": 30, "at": "2026-10-01T10:01:05Z"},
            "b": {"task": "AB-8", "seconds": 30, "at": "2026-10-01T10:01:05Z"},
            "c": {"task": "AB-7", "seconds": "bad", "at": "2026-10-01T10:01:05Z"},
        }
        self.assertEqual(timesplit.runs(timings, "AB-7"), [check_run(35, 30)])


class HarvestTimeTest(unittest.TestCase):
    def setUp(self):
        self.cfg = make_project()
        self.claude, self.codex = support.mkdtemp(), support.mkdtemp()
        idle_tail_log(self.claude / "proj" / "s1.jsonl", str(self.cfg.root))
        self.db = store.Store(self.cfg.root)
        self.db.append(
            store.TIMINGS,
            {"id": "t1", "kind": "timing", "name": "check", "seconds": 30.0, "task": "AB-7",
             "ok": True, "full": False, "at": "2026-10-01T10:01:05Z"},
        )  # fmt: skip

    def harvest(self):
        return run(self.cfg, ["harvest", "--all"], claude=self.claude, codex=self.codex)

    def attempt(self):
        (rec,) = self.db.load(store.ATTEMPTS).values()
        return rec

    def test_harvest_records_the_split_and_duration_excludes_idle(self):
        self.harvest()
        rec = self.attempt()
        self.assertEqual((rec["duration_s"], rec["wall_s"], rec["active_s"]), (110, 7200, 45))
        self.assertEqual(rec["time"]["idle_s"], 7090)
        self.assertEqual(rec["time"]["check_s"], 30)
        text = self.db.path(store.ATTEMPTS).read_text()
        self.assertNotIn("toolu_synthetic", text)

    def test_existing_records_are_recomputed_on_the_next_harvest(self):
        self.harvest()
        rec = self.attempt()
        old = {k: v for k, v in rec.items() if k not in ("wall_s", "time", "active_s")}
        self.db.append(store.ATTEMPTS, {**old, "duration_s": 7200})  # the pre-split shape
        self.assertIn("wrote 1", self.harvest()[1])
        self.assertEqual(self.attempt(), rec)
        self.assertIn("wrote 0", self.harvest()[1])


class ReportSplitTest(unittest.TestCase):
    def setUp(self):
        self.cfg = make_project()
        self.db = store.Store(self.cfg.root)

    def add(self, ident, time=None):
        rec = {"id": ident, "task": "AB-7", "model": "m", "duration_s": 60}
        if time:
            rec["time"] = time
        self.db.append(store.ATTEMPTS, rec)

    def test_report_averages_the_split_over_attempts_with_a_time_record(self):
        from ravdo.telemetry import report

        self.add("a", {"model_s": 60, "check_s": 120, "tools_s": 0, "idle_s": 600})
        self.add("b", {"model_s": 180, "check_s": 0, "tools_s": 60, "idle_s": 0})
        self.add("old")  # no time record: stays out of the averages
        (row,) = report.summarize(self.db, "model", {})
        self.assertEqual(row["attempts"], 3)
        self.assertEqual(row["avg_model_minutes"], 2.0)
        self.assertEqual(row["avg_check_minutes"], 1.0)
        self.assertEqual(row["avg_tools_minutes"], 0.5)
        self.assertEqual(row["avg_idle_minutes"], 5.0)
        data = json.loads(run(self.cfg, ["report", "--json"])[1])
        self.assertEqual(data["model"][0]["avg_idle_minutes"], 5.0)

    def test_report_leaves_the_split_blank_without_any_time_record(self):
        from ravdo.telemetry import report

        self.add("old")
        (row,) = report.summarize(self.db, "model", {})
        for k in ("model", "check", "tools", "idle"):
            self.assertIsNone(row[f"avg_{k}_minutes"])


if __name__ == "__main__":
    unittest.main()
