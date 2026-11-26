"""RV-44: attempts record context size and cache reads/writes; report averages them."""

import json
import unittest

import support  # noqa: F401
from ravdo.telemetry import report, sources, store
from test_telemetry import make_project, run
from test_telemetry_time import at, prompt, write

CWD, BRANCH = "/synthetic/demo", "feat/ab-7-thing"


def reply(secs, mid, inp, read, made):
    return {
        "type": "assistant",
        "timestamp": at(secs),
        "message": {
            "id": mid,
            "role": "assistant",
            "model": "claude-sonnet-5-5",
            "content": [],
            "usage": {
                "input_tokens": inp,
                "output_tokens": 7,
                "cache_read_input_tokens": read,
                "cache_creation_input_tokens": made,
            },
        },
    }


def claude_log(path, cwd=CWD):
    return write(
        path,
        [
            prompt(0, cwd, BRANCH),
            reply(10, "m1", 100, 0, 900),  # context 1000
            reply(11, "m1", 100, 0, 900),  # streamed duplicate of m1
            reply(20, "m2", 50, 900, 2050),  # context 3000, the peak
            reply(30, "m3", 0, 0, 0),  # no usage reported: not a request
        ],
    )


def codex_usage(secs, total, last=None, cache_write=True):
    def usage(inp, cached, made):
        out = {"input_tokens": inp, "cached_input_tokens": cached, "output_tokens": 5}
        if cache_write:
            out["cache_write_input_tokens"] = made
        out["total_tokens"] = inp + 5
        return out

    info = {"total_token_usage": usage(*total)}
    if last:
        info["last_token_usage"] = usage(*last)
    return {
        "timestamp": at(secs),
        "type": "event_msg",
        "payload": {"type": "token_count", "info": info},
    }


def codex_log(path, lines, cwd=CWD):
    head = [
        {
            "timestamp": at(0),
            "type": "session_meta",
            "payload": {"cwd": cwd, "git": {"branch": BRANCH}},
        },
        {"timestamp": at(1), "type": "turn_context", "payload": {"cwd": cwd, "model": "gpt-x"}},
    ]
    return write(path, head + lines)


class HarvestContextTest(unittest.TestCase):
    def setUp(self):
        self.cfg = make_project()
        self.dir = self.cfg.root / "logs"

    def test_claude_context_is_input_plus_cache_per_request_with_duplicates_collapsed(self):
        sess = sources.parse_claude(claude_log(self.dir / "c.jsonl"))
        self.assertEqual(
            sess.context,
            {"peak": 3000, "avg": 2000, "requests": 2, "cache_read": 900, "cache_write": 2950},
        )

    def test_codex_context_comes_from_the_last_turn_usage_counted_once_per_change(self):
        path = codex_log(
            self.dir / "rollout-a.jsonl",
            [
                codex_usage(5, (1000, 400, 30), (1000, 400, 30)),
                codex_usage(6, (1000, 400, 30), (1000, 400, 30)),  # repeated event
                codex_usage(9, (4000, 2400, 50), (3000, 2000, 20)),
            ],
        )
        sess = sources.parse_codex(path)
        self.assertEqual(
            sess.context,
            {"peak": 3000, "avg": 2000, "requests": 2, "cache_read": 2400, "cache_write": 50},
        )
        self.assertEqual(
            sess.tokens,
            {
                "input": 1550,
                "output": 5,
                "cache_read": 2400,
                "cache_write": 50,
                "cache_write_long": 0,
            },
        )

    def test_codex_cache_writes_are_priced_once_on_the_harvested_attempt(self):
        codex_log(
            self.dir / "codex" / "rollout-priced.jsonl",
            [
                codex_usage(5, (1000, 400, 30)),
                codex_usage(6, (1000, 400, 30)),
                codex_usage(9, (4000, 2400, 50)),
            ],
            str(self.cfg.root),
        )
        rc, _, _ = run(
            self.cfg, ["harvest", "--all"], claude=self.dir / "claude", codex=self.dir / "codex"
        )
        self.assertEqual(rc, 0)
        db = store.Store(self.cfg.root)
        (attempt,) = db.load(store.ATTEMPTS).values()
        self.assertEqual(attempt["tokens"]["cache_write"], 50)
        self.assertEqual(attempt["tokens"]["input"], 1550)
        rates = {"gpt-x": {"input": 2, "output": 4, "cache_read": 1, "cache_write": 3}}
        (row,) = report.summarize(db, "provider", rates)
        self.assertAlmostEqual(row["cost_usd"], (1550 * 2 + 5 * 4 + 2400 + 50 * 3) / 1e6)

    def test_codex_cache_write_counts_are_sanitized_and_input_is_nonnegative(self):
        for writes, expected_write, expected_input in (
            (None, 0, 600),
            (0, 0, 600),
            (-1, 0, 600),
            (True, 0, 600),
            ("30", 0, 600),
            (700, 700, 0),
        ):
            with self.subTest(writes=writes):
                path = codex_log(
                    self.dir / "rollout-sanitized.jsonl", [codex_usage(5, (1000, 400, writes))]
                )
                tokens = sources.parse_codex(path).tokens
                self.assertEqual(tokens["cache_write"], expected_write)
                self.assertEqual(tokens["input"], expected_input)

    def test_codex_without_turn_usage_or_cache_writes_leaves_them_out(self):
        totals_only = codex_log(
            self.dir / "rollout-b.jsonl", [codex_usage(5, (1000, 400, 0), cache_write=False)]
        )
        self.assertIsNone(sources.parse_codex(totals_only).context)
        no_writes = codex_log(
            self.dir / "rollout-c.jsonl",
            [codex_usage(5, (1000, 400, 0), (1000, 400, 0), cache_write=False)],
        )
        self.assertIsNone(sources.parse_codex(no_writes).context["cache_write"])

    def test_harvest_records_context_and_cache_counts_on_the_attempt(self):
        root = str(self.cfg.root)
        claude_log(self.dir / "claude" / "p" / "s.jsonl", root)
        codex_log(
            self.dir / "codex" / "rollout-d.jsonl",
            [codex_usage(5, (1000, 400, 0), (1000, 400, 0), cache_write=False)],
            root,
        )
        run(self.cfg, ["harvest", "--all"], claude=self.dir / "claude", codex=self.dir / "codex")
        recs = {a["provider"]: a for a in store.Store(self.cfg.root).load(store.ATTEMPTS).values()}
        self.assertEqual(
            recs["claude"]["context"],
            {"peak": 3000, "avg": 2000, "requests": 2, "cache_read": 900, "cache_write": 2950},
        )
        self.assertEqual(
            recs["codex"]["context"],
            {"peak": 1000, "avg": 1000, "requests": 1, "cache_read": 400, "cache_write": None},
        )


class ReportContextTest(unittest.TestCase):
    def setUp(self):
        self.cfg = make_project()
        self.db = store.Store(self.cfg.root)

    def add(self, ident, started="2026-10-01T10:00:00Z", context=None, size="S"):
        rec = {"id": ident, "task": "AB-7", "model": "m", "size": size, "started": started}
        if context:
            rec["context"] = context
        self.db.append(store.ATTEMPTS, rec)

    def ctx(self, avg, peak, read, write=None):
        return {"peak": peak, "avg": avg, "requests": 3, "cache_read": read, "cache_write": write}

    def test_report_averages_context_over_attempts_that_record_it(self):
        self.add("a", context=self.ctx(1000, 3000, 500, 200))
        self.add("b", context=self.ctx(3000, 5000, 1500))  # codex-like: no cache writes
        self.add("old")  # harvested before RV-44: stays out of the averages
        (row,) = report.summarize(self.db, "size", {})
        self.assertEqual(row["avg_context"], 2000)
        self.assertEqual(row["avg_peak_context"], 4000)
        self.assertEqual(row["avg_cache_read"], 1000)
        self.assertEqual(row["avg_cache_write"], 200)

    def test_report_leaves_context_blank_without_any_record(self):
        self.add("old")
        (row,) = report.summarize(self.db, "period", {})
        for key in ("avg_context", "avg_peak_context", "avg_cache_read", "avg_cache_write"):
            self.assertIsNone(row[key])
        self.assertIsNone(row["context_delta"])
        self.assertIn("-", report.table([row]))

    def test_period_rows_show_the_change_in_average_context(self):
        self.add("sep", "2026-09-03T10:00:00Z", self.ctx(1000, 2000, 10))
        self.add("oct", "2026-10-03T10:00:00Z")  # no context: blank delta, chain continues
        self.add("nov", "2026-11-03T10:00:00Z", self.ctx(1500, 2000, 10))
        rows = report.summarize(self.db, "period", {})
        self.assertEqual([r["context_delta"] for r in rows], [None, None, 500])
        self.assertNotIn("context_delta", report.summarize(self.db, "size", {})[0])

    def test_cli_report_by_size_and_period_shows_average_context(self):
        self.add("a", context=self.ctx(1000, 3000, 500, 200), size="M")
        rc, out, _ = run(self.cfg, ["report", "--by", "size,period", "--json"])
        self.assertEqual(rc, 0)
        data = json.loads(out)
        self.assertEqual(set(data), {"size", "period", "timing"})
        self.assertEqual(data["size"][0]["avg_context"], 1000)
        self.assertEqual(data["period"][0]["avg_context"], 1000)
        self.assertEqual(run(self.cfg, ["report", "--by", "size,nope"])[0], 2)


if __name__ == "__main__":
    unittest.main()
