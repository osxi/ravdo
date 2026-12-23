import contextlib
import io
import json
import shutil
import subprocess
import unittest
from pathlib import Path
from unittest import mock

import support  # noqa: F401
from ravdo import check, config, telemetry
from ravdo.telemetry import harvest, prices, report, settings, sources, store

SECRET = "SECRET-PROMPT-TEXT"  # privacy-ok


def git(root, *args):
    subprocess.run(
        ["git", "-C", str(root), "-c", "user.name=t", "-c", "user.email=t@example.com", *args],
        check=True,
        capture_output=True,
    )


def make_project() -> config.Config:
    root = support.mkdtemp().resolve()
    git(root, "init", "-q", "-b", "main")
    (root / "ravdo.toml").write_text(
        '[project]\nname = "demo"\nprefix = "AB"\n[board.roadmap_categories]\nCORE = "core"\n'
        '[telemetry.subsystems]\nlib = ["src/"]\n[hotspots.files]\n"src/big.py" = 100\n'
        '[commands]\nlint = "true"\ntest = "true"\n'
    )
    (root / "backlog/tasks").mkdir(parents=True)
    (root / "backlog/tasks/ab-7 - Thing.md").write_text(
        "---\nid: AB-7\ntitle: '[CORE-001] Thing'\nlabels:\n  - P1\n  - size-M\n---\n"
    )
    (root / "src").mkdir()
    (root / "src/big.py").write_text("x\n")
    git(root, "add", "-A")
    git(root, "commit", "-qm", "init")
    git(root, "checkout", "-qb", "feat/ab-7-thing")
    (root / "src/big.py").write_text("y\n")
    git(root, "commit", "-qam", "work")
    git(root, "checkout", "-q", "main")
    return config.load(root)


def write(path: Path, lines: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(json.dumps(x) for x in lines) + "\nnot json{\n")


def claude_session(base: Path, name: str, cwd: str, branch: str) -> None:
    usage = {
        "input_tokens": 10,
        "output_tokens": 5,
        "cache_read_input_tokens": 100,
        "cache_creation_input_tokens": 7,
    }
    write(
        base / "proj" / f"{name}.jsonl",
        [
            {
                "type": "user",
                "cwd": cwd,
                "gitBranch": branch,
                "timestamp": "2026-10-01T10:00:00Z",
                "sessionId": "acct-1234",
                "message": {"role": "user", "content": SECRET},
            },
            {
                "type": "assistant",
                "cwd": cwd,
                "timestamp": "2026-10-01T10:10:00Z",
                "message": {
                    "id": "m1",
                    "model": "claude-sonnet-5-5",
                    "usage": usage,
                    "content": [{"type": "tool_use", "input": {"file_path": "/secret/path"}}],
                },
            },
            {
                "type": "assistant",
                "cwd": cwd,
                "timestamp": "2026-10-01T10:10:01Z",
                "message": {
                    "id": "m1",
                    "model": "claude-sonnet-5-5",
                    "usage": usage,
                    "content": [],
                },
            },
        ],
    )


def codex_session(base: Path, name: str, cwd: str, branch: str) -> None:
    write(
        base / "2026/10/01" / f"rollout-{name}.jsonl",
        [
            {
                "timestamp": "2026-10-01T11:00:00Z",
                "type": "session_meta",
                "payload": {"id": "acct-9", "cwd": cwd, "git": {"branch": branch}},
            },
            {
                "timestamp": "2026-10-01T11:01:00Z",
                "type": "turn_context",
                "payload": {"cwd": cwd, "model": "gpt-5-codex", "effort": "high"},
            },
            {
                "timestamp": "2026-10-01T11:02:00Z",
                "type": "response_item",
                "payload": {"text": SECRET},
            },
            {
                "timestamp": "2026-10-01T11:30:00Z",
                "type": "event_msg",
                "payload": {
                    "type": "token_count",
                    "info": {
                        "total_token_usage": {
                            "input_tokens": 1000,
                            "cached_input_tokens": 400,
                            "output_tokens": 50,
                        }
                    },
                },
            },
        ],
    )


def run(cfg, argv, **kw):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        rc = telemetry.main(argv, cfg, **kw)
    return rc, out.getvalue(), err.getvalue()


class TelemetryTest(unittest.TestCase):
    def setUp(self):
        self.cfg = make_project()
        self.claude = support.mkdtemp()
        self.codex = support.mkdtemp()
        self.root = str(self.cfg.root)
        claude_session(self.claude, "s1", self.root, "feat/ab-7-thing")
        codex_session(self.codex, "c1", self.root, "feat/ab-7-thing")
        claude_session(self.claude, "decoy", "/somewhere/else", "feat/ab-7-thing")
        codex_session(self.codex, "decoy", "/somewhere/else", "feat/ab-7-thing")
        self.db = store.Store(self.cfg.root)

    def harvest(self, arg="--all"):
        return run(self.cfg, ["harvest", arg], claude=self.claude, codex=self.codex)

    def test_harvest_writes_one_attempt_per_project_session_and_ignores_decoys(self):
        rc, out, err = self.harvest()
        self.assertEqual(rc, 0)
        self.assertIn("harvested 2 session(s), wrote 2", out)
        self.assertIn("skipped 2", err)  # the junk line in each log is counted, not fatal
        attempts = self.db.load(store.ATTEMPTS)
        by = {a["provider"]: a for a in attempts.values()}
        self.assertEqual(set(by), {"claude", "codex"})
        self.assertEqual(by["claude"]["task"], "AB-7")
        self.assertEqual(
            by["claude"]["tokens"],
            {"input": 10, "output": 5, "cache_read": 100, "cache_write": 7, "cache_write_long": 0},
        )
        self.assertEqual(by["claude"]["duration_s"], 601)
        self.assertEqual(by["claude"]["turns"], 1)
        self.assertEqual((by["claude"]["category"], by["claude"]["size"]), ("CORE", "M"))
        self.assertEqual(by["claude"]["subsystems"], ["lib"])
        self.assertEqual(by["claude"]["hotspots_touched"], 1)
        self.assertEqual((by["codex"]["model"], by["codex"]["effort"]), ("gpt-5-codex", "high"))
        self.assertEqual(
            by["codex"]["tokens"],
            {
                "input": 600,
                "output": 50,
                "cache_read": 400,
                "cache_write": 0,
                "cache_write_long": 0,
            },
        )

    def test_harvest_is_idempotent_and_filters_by_task(self):
        self.harvest()
        self.assertIn("wrote 0", self.harvest()[1])
        self.assertIn("harvested 0", self.harvest("AB-8")[1])
        self.assertIn("harvested 2", self.harvest("ab-7")[1])
        self.assertEqual(len(self.db.path(store.ATTEMPTS).read_text().splitlines()), 2)

    def test_worktree_sessions_count_and_other_dirs_do_not(self):
        wt = self.cfg.root.parent / (self.cfg.root.name + "-wt")
        self.addCleanup(shutil.rmtree, wt, True)
        git(self.cfg.root, "worktree", "add", "-q", str(wt), "feat/ab-7-thing")
        claude_session(self.claude, "wt", str(wt / "src"), "feat/ab-7-thing")
        self.assertIn("harvested 3", self.harvest()[1])

    def test_removed_worktree_session_is_owned_by_branch_and_path_pattern(self):
        gone = Path("/nonexistent-wts") / self.cfg.root.name / "feat-ab-7-gone"  # never created
        claude_session(self.claude, "gone", str(gone / "src"), "feat/ab-7-thing")
        claude_session(self.claude, "other", str(gone / "src"), "feat/zz-9-thing")
        self.assertIn("harvested 3", self.harvest()[1])
        text = "".join(p.read_text() for p in self.db.dir.glob("*.jsonl"))
        self.assertNotIn(gone.name, text)

    def test_store_never_holds_prompts_paths_or_account_ids(self):
        self.harvest()
        run(self.cfg, ["outcome", "AB-7", "accepted", "true"])
        text = "".join(p.read_text() for p in self.db.dir.glob("*.jsonl"))
        for forbidden in (
            SECRET,
            "/secret/path",
            "acct-1234",
            "acct-9",
            "/somewhere",
            self.root,
            "s1",
        ):
            self.assertNotIn(forbidden, text)

    def test_outcomes_fold_last_value_wins_and_validate(self):
        for args in (
            ["accepted", "false"],
            ["accepted", "true"],
            ["corrections", "2"],
            ["corrections", "3"],
            ["escalated_to", "opus"],
            ["check_full", "yes"],
            ["regression", "no"],
        ):
            self.assertEqual(run(self.cfg, ["outcome", "AB-7", *args])[0], 0)
        self.assertEqual(
            report.fold_outcomes(self.db)["AB-7"],
            {
                "accepted": True,
                "corrections": 3,
                "escalated_to": "opus",
                "check_full": True,
                "regression": False,
            },
        )
        for bad in (
            ["AB-7", "mood", "1"],
            ["XX-7", "accepted", "true"],
            ["AB-7", "corrections", "x"],
            ["AB-7", "accepted", "maybe"],
            ["AB-7", "escalated_to", "/home/me"],
        ):
            self.assertEqual(run(self.cfg, ["outcome", *bad])[0], 2)

    def test_merge_commit_marks_accepted_unless_set_by_hand(self):
        git(self.cfg.root, "commit", "-q", "--allow-empty", "-m", "Merge feat/ab-7-thing (AB-7)")
        self.harvest()
        self.assertTrue(report.fold_outcomes(self.db)["AB-7"]["accepted"])
        run(self.cfg, ["outcome", "AB-7", "accepted", "false"])
        self.harvest()
        self.assertFalse(report.fold_outcomes(self.db)["AB-7"]["accepted"])

    def test_coordinator_slice_records_an_attempt_and_acceptance_marked_coordinator(self):
        rc, out, _ = run(self.cfg, ["coordinator", "ab-7", "--seconds", "90"])
        self.assertEqual(rc, 0)
        self.assertIn("AB-7", out)
        attempt = self.db.load(store.ATTEMPTS)["coordinator:AB-7"]
        self.assertEqual(
            {k: attempt[k] for k in ("kind", "provider", "source", "task", "duration_s")},
            {
                "kind": "attempt",
                "provider": "coordinator",
                "source": "coordinator",
                "task": "AB-7",
                "duration_s": 90,
            },
        )
        self.assertEqual((attempt["category"], attempt["size"]), ("CORE", "M"))
        outcome = self.db.load(store.OUTCOMES)["AB-7:accepted"]
        self.assertEqual((outcome["value"], outcome["source"]), (True, "coordinator"))
        # Running it again changes nothing; a hand-set acceptance is never overwritten.
        run(self.cfg, ["outcome", "AB-7", "accepted", "false"])
        run(self.cfg, ["coordinator", "AB-7", "--seconds", "90"])
        self.assertFalse(report.fold_outcomes(self.db)["AB-7"]["accepted"])
        rows = json.loads(run(self.cfg, ["report", "--json"])[1])["provider"]
        self.assertIn("coordinator", {r["provider"] for r in rows})

    def test_coordinator_slice_rejects_bad_arguments(self):
        for bad in (
            ["coordinator"],
            ["coordinator", "XX-7"],
            ["coordinator", "AB-7", "--seconds", "x"],
            ["coordinator", "AB-7", "--seconds"],
            ["coordinator", "AB-7", "--oops"],
        ):
            with self.subTest(bad=bad):
                self.assertEqual(run(self.cfg, bad)[0], 2)
        self.assertFalse(self.db.path(store.ATTEMPTS).exists())

    def test_report_groups_by_each_dimension(self):
        self.harvest()
        run(self.cfg, ["outcome", "AB-7", "accepted", "true"])
        run(self.cfg, ["outcome", "AB-7", "corrections", "2"])
        rc, out, _ = run(self.cfg, ["report", "--role", "all", "--json"])
        data = json.loads(out)
        self.assertEqual(rc, 0)
        self.assertEqual({r["provider"] for r in data["provider"]}, {"claude", "codex"})
        self.assertEqual(data["size"][0]["attempts"], 2)
        self.assertEqual(data["period"][0]["period"], "2026-10")
        self.assertEqual(data["category"][0]["accepted"], "2/2")
        self.assertEqual(data["category"][0]["avg_corrections"], 2.0)
        text = run(self.cfg, ["report", "--role", "all", "--by", "model"])[1]
        self.assertIn("gpt-5-codex", text)
        self.assertEqual(run(self.cfg, ["report", "--by", "nope"])[0], 2)

    def test_cli_report_prices_each_slice_from_the_file_and_propagates_unknown(self):
        path = self.cfg.root / "rates.json"
        path.write_text(json.dumps({"models": {"synthetic": {"input": 2, "output": 4}}}))
        attempt = {
            "task": "AB-7",
            "provider": "synthetic",
            "model": "synthetic-20261001",
            "effort": "high",
            "category": "CORE",
            "size": "S",
            "started": "2026-10-01T00:00:00Z",
            "tokens": {"input": 1000000, "output": 500000},
        }
        for ident in ("first", "second"):
            self.db.append(store.ATTEMPTS, {**attempt, "id": ident})
        with mock.patch.object(prices, "PRICES_FILE", path):
            rc, out, err = run(self.cfg, ["report", "--json"])
            self.assertEqual((rc, err), (0, ""))
            data = json.loads(out)
            for dim in report.DIMENSIONS:
                self.assertEqual(data[dim][0]["cost_usd"], 8.0, dim)
            text = run(self.cfg, ["report", "--by", "category"])[1]
            self.assertIn("cost_usd", text)
            self.assertIn("8.0", text)
            self.db.append(store.ATTEMPTS, {**attempt, "id": "third", "model": "unpriced"})
            data = json.loads(run(self.cfg, ["report", "--json"])[1])
            for dim in report.DIMENSIONS:
                if dim != "model":
                    self.assertEqual(data[dim][0]["cost_usd"], "unknown", dim)
            by_model = {row["model"]: row["cost_usd"] for row in data["model"]}
            self.assertEqual(by_model, {"synthetic-20261001": 8.0, "unpriced": "unknown"})
            self.assertIn("unknown", run(self.cfg, ["report", "--by", "category"])[1])

    def test_check_and_test_runs_append_timing_records(self):
        with (
            contextlib.redirect_stdout(io.StringIO()),
            mock.patch.object(check, "quick_steps", return_value=[]),
        ):
            check.run(self.cfg)
            check.passthrough(self.cfg, "test", [])
        names = sorted(r["name"] for r in self.db.load(store.TIMINGS).values())
        self.assertEqual(names, ["lint", "test", "test"])
        self.assertTrue(all(r["ok"] for r in self.db.load(store.TIMINGS).values()))
        self.assertEqual({r["run"] for r in report.timing_rows(self.db)}, {"lint", "test"})

    def test_malformed_logs_never_crash(self):
        (self.claude / "proj" / "bad.jsonl").write_text('{"cwd": 5}\n[1]\n\x00\n')
        (self.codex / "2026" / "rollout-bad.jsonl").parent.mkdir(exist_ok=True)
        (self.codex / "2026" / "rollout-bad.jsonl").write_text("[]\n")
        self.assertEqual(self.harvest()[0], 0)
        self.assertEqual(sources.peek_cwd(self.claude / "proj" / "missing.jsonl"), "")

    def test_cache_write_split_handles_legacy_partial_and_malformed_usage(self):
        for usage, expected in (
            ({"cache_creation_input_tokens": 7}, (7, 0)),
            (
                {
                    "cache_creation_input_tokens": 7,
                    "cache_creation": {"ephemeral_1h_input_tokens": 5},
                },
                (2, 5),
            ),
            (
                {
                    "cache_creation": {
                        "ephemeral_5m_input_tokens": 2,
                        "ephemeral_1h_input_tokens": 5,
                    }
                },
                (2, 5),
            ),
            ({"cache_creation_input_tokens": 7, "cache_creation": []}, (7, 0)),
            (
                {
                    "cache_creation": {
                        "ephemeral_5m_input_tokens": True,
                        "ephemeral_1h_input_tokens": -1,
                    }
                },
                (0, 0),
            ),
        ):
            with self.subTest(usage=usage):
                counts = sources.cache_writes(usage)
                self.assertEqual((counts["cache_write"], counts["cache_write_long"]), expected)

    def test_ignore_rules_cover_the_store_but_not_the_package(self):
        root = support.mkdtemp()
        git(root, "init", "-q")
        block = (support.REPO / "framework/templates/blocks/gitignore.txt").read_text()
        (root / ".gitignore").write_text(block)

        def ignored(rel):
            return (
                subprocess.run(["git", "-C", str(root), "check-ignore", "-q", rel]).returncode == 0
            )

        self.assertTrue(ignored("telemetry/attempts.jsonl"))
        self.assertFalse(ignored("framework/lib/ravdo/telemetry/store.py"))

    def test_store_skips_garbage_lines(self):
        self.db.dir.mkdir()
        self.db.path("x").write_text('garbage\n{"id":"a","v":1}\n{"id":"a","v":2}\n[3]\n')
        self.assertEqual(self.db.load("x"), {"a": {"id": "a", "v": 2}})


def iteration(kind: str, i: int, o: int, cr: int, cw: int, model: str | None = None) -> dict:
    it = {
        "type": kind,
        "input_tokens": i,
        "output_tokens": o,
        "cache_read_input_tokens": cr,
        "cache_creation_input_tokens": cw,
    }
    return {**it, "model": model} if model else it


def advisor_session(base: Path, name: str, cwd: str, branch: str, advisor: bool = True) -> None:
    """A worker session; with `advisor`, two messages carry advisor_message iterations."""

    def turn(mid: str, ts: str, extra: list[dict]) -> dict:
        usage = {"input_tokens": 10, "output_tokens": 5, "cache_read_input_tokens": 100}
        usage["cache_creation_input_tokens"] = 7
        # like real logs: top-level usage is the sum of the message iterations
        usage["iterations"] = [
            iteration("message", 4, 2, 40, 3),
            *extra,
            iteration("message", 6, 3, 60, 4),
        ]
        return {
            "type": "assistant",
            "cwd": cwd,
            "gitBranch": branch,
            "timestamp": ts,
            "message": {"id": mid, "model": "claude-sonnet-5-5", "usage": usage},
        }

    first = [iteration("advisor_message", 1000, 200, 30, 40, "claude-opus-5-5")] * advisor
    second = [iteration("advisor_message", 500, 100, 0, 0, "claude-opus-5-5")] * advisor
    rows = [turn("m1", "2026-10-01T10:00:00Z", first), turn("m1", "2026-10-01T10:00:01Z", first)]
    rows.append(turn("m2", "2026-10-01T10:05:00Z", second))
    write(base / "proj" / f"{name}.jsonl", rows)


RATES = {
    "claude-sonnet-5-5": {"input": 1.0, "output": 2.0, "cache_read": 0.5, "cache_write": 1.5},
    "claude-opus-5-5": {"input": 10.0, "output": 20.0, "cache_read": 5.0, "cache_write": 15.0},
}
OPUS = {"input": 1500, "output": 300, "cache_read": 30, "cache_write": 40, "cache_write_long": 0}


class AdvisorTest(unittest.TestCase):
    def setUp(self):
        self.cfg = make_project()
        self.claude = support.mkdtemp()
        self.codex = support.mkdtemp()
        self.db = store.Store(self.cfg.root)

    def harvest(self, advisor: bool = True) -> dict:
        advisor_session(self.claude, "a1", str(self.cfg.root), "feat/ab-7-thing", advisor)
        rc = run(self.cfg, ["harvest", "--all"], claude=self.claude, codex=self.codex)[0]
        self.assertEqual(rc, 0)
        return next(iter(self.db.load("attempts").values()))

    def test_parse_sums_advisor_iterations_per_model_apart_from_the_worker(self):
        advisor_session(self.claude, "p", "/x", "feat/ab-7-thing")
        sess = sources.parse_claude(self.claude / "proj" / "p.jsonl")
        self.assertEqual(sess.model, "claude-sonnet-5-5")
        self.assertEqual(sess.advisor, {"claude-opus-5-5": OPUS})
        # streamed duplicate of m1 collapses; worker totals exclude advisor tokens
        self.assertEqual(sess.tokens["input"], 20)

    def test_harvest_records_advisor_tokens_per_model(self):
        rec = self.harvest()
        self.assertEqual(rec["model"], "claude-sonnet-5-5")
        self.assertEqual(rec["tokens"]["input"], 20)
        self.assertEqual(rec["advisor"], {"claude-opus-5-5": OPUS})

    def test_harvest_and_report_keep_short_and_long_cache_writes(self):
        advisor_session(self.claude, "split", str(self.cfg.root), "feat/ab-7-thing")
        path = self.claude / "proj" / "split.jsonl"
        rows = [json.loads(line) for line in path.read_text().splitlines()[:-1]]
        for row in rows:
            usage = row["message"]["usage"]
            usage["cache_creation"] = {
                "ephemeral_5m_input_tokens": 2,
                "ephemeral_1h_input_tokens": 5,
            }
            for it in usage["iterations"]:
                if it["type"] == "advisor_message" and it["cache_creation_input_tokens"]:
                    it["cache_creation"] = {
                        "ephemeral_5m_input_tokens": 10,
                        "ephemeral_1h_input_tokens": 30,
                    }
        write(path, rows)
        self.assertEqual(
            run(self.cfg, ["harvest", "--all"], claude=self.claude, codex=self.codex)[0], 0
        )
        rec = next(iter(self.db.load("attempts").values()))
        self.assertEqual((rec["tokens"]["cache_write"], rec["tokens"]["cache_write_long"]), (4, 10))
        advisor = rec["advisor"]["claude-opus-5-5"]
        self.assertEqual((advisor["cache_write"], advisor["cache_write_long"]), (10, 30))
        rates = {
            model: {**rate, "cache_write_long": rate["cache_write"] * 2}
            for model, rate in RATES.items()
        }
        row = report.summarize(self.db, "model", rates)[0]
        self.assertEqual(row["tokens"], 244 + 1870)
        expected = (20 + 20 + 100 + 4 * 1.5 + 10 * 3 + 15000 + 6000 + 150 + 10 * 15 + 30 * 30) / 1e6
        self.assertAlmostEqual(row["cost_usd"], expected, places=6)

    def test_session_without_advisor_has_no_advisor_field(self):
        self.assertNotIn("advisor", self.harvest(advisor=False))

    def test_bad_advisor_shapes_are_skipped_not_fatal(self):
        advisor_session(self.claude, "p", "/x", "feat/ab-7-thing")
        path = self.claude / "proj" / "p.jsonl"
        row = json.loads(path.read_text().splitlines()[0])
        row["message"]["id"] = "odd"
        row["message"]["usage"]["iterations"] = [
            "x",
            {"type": "advisor_message", "input_tokens": 5},
            iteration("advisor_message", 1, 1, 0, 0, "model with spaces and ; junk"),
            iteration("advisor_message", True, -3, 0, 0, "claude-opus-5-5"),
        ]
        write(path, [row])
        sess = sources.parse_claude(path)
        self.assertEqual(sess.advisor["unknown"]["input"], 5)
        rec = harvest.attempt_record(settings.load(self.cfg), sess)
        unknown = {
            "input": 6,
            "output": 1,
            "cache_read": 0,
            "cache_write": 0,
            "cache_write_long": 0,
        }
        self.assertEqual(rec["advisor"], {"unknown": unknown})

    def test_report_counts_advisor_tokens_and_prices_them_by_their_model(self):
        self.harvest()
        row = report.summarize(self.db, "model", RATES)[0]
        self.assertEqual(row["tokens"], 244 + 1870)
        self.assertEqual(row["advisor_tokens"], 1870)
        worker = (20 * 1.0 + 10 * 2.0 + 200 * 0.5 + 14 * 1.5) / 1e6
        advisor = (1500 * 10.0 + 300 * 20.0 + 30 * 5.0 + 40 * 15.0) / 1e6
        self.assertAlmostEqual(row["cost_usd"], worker + advisor, places=6)

    def test_report_without_advisor_has_zero_advisor_tokens_and_worker_only_cost(self):
        self.harvest(advisor=False)
        row = report.summarize(self.db, "model", RATES)[0]
        self.assertEqual((row["tokens"], row["advisor_tokens"]), (244, 0))
        self.assertAlmostEqual(
            row["cost_usd"], (20 * 1.0 + 10 * 2.0 + 200 * 0.5 + 14 * 1.5) / 1e6, places=6
        )

    def test_cost_is_unknown_when_any_model_has_no_price(self):
        self.harvest()
        rates = {"claude-sonnet-5-5": RATES["claude-sonnet-5-5"]}  # no advisor price
        self.assertEqual(report.summarize(self.db, "model", rates)[0]["cost_usd"], "unknown")
        self.assertEqual(report.summarize(self.db, "model", {})[0]["cost_usd"], "unknown")

    def test_cli_report_shows_the_advisor_column(self):
        self.harvest()
        text = run(self.cfg, ["report", "--role", "all", "--by", "model"])[1]
        self.assertIn("advisor_tokens", text)
        data = json.loads(run(self.cfg, ["report", "--role", "all", "--json"])[1])
        self.assertEqual(data["provider"][0]["advisor_tokens"], 1870)

    def test_store_holds_only_counts_and_model_labels_for_advisor(self):
        self.harvest()
        raw = self.db.path("attempts").read_text()
        self.assertNotIn("junk", raw)
        self.assertIn("claude-opus-5-5", raw)


if __name__ == "__main__":
    unittest.main()
