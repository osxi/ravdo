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
from ravdo.telemetry import report, sources, store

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
            by["claude"]["tokens"], {"input": 10, "output": 5, "cache_read": 100, "cache_write": 7}
        )
        self.assertEqual(by["claude"]["duration_s"], 601)
        self.assertEqual(by["claude"]["turns"], 1)
        self.assertEqual((by["claude"]["category"], by["claude"]["size"]), ("CORE", "M"))
        self.assertEqual(by["claude"]["subsystems"], ["lib"])
        self.assertEqual(by["claude"]["hotspots_touched"], 1)
        self.assertEqual((by["codex"]["model"], by["codex"]["effort"]), ("gpt-5-codex", "high"))
        self.assertEqual(
            by["codex"]["tokens"], {"input": 600, "output": 50, "cache_read": 400, "cache_write": 0}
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

    def test_report_groups_by_each_dimension(self):
        self.harvest()
        run(self.cfg, ["outcome", "AB-7", "accepted", "true"])
        run(self.cfg, ["outcome", "AB-7", "corrections", "2"])
        rc, out, _ = run(self.cfg, ["report", "--json"])
        data = json.loads(out)
        self.assertEqual(rc, 0)
        self.assertEqual({r["provider"] for r in data["provider"]}, {"claude", "codex"})
        self.assertEqual(data["size"][0]["attempts"], 2)
        self.assertEqual(data["period"][0]["period"], "2026-10")
        self.assertEqual(data["category"][0]["accepted"], "2/2")
        self.assertEqual(data["category"][0]["avg_corrections"], 2.0)
        text = run(self.cfg, ["report", "--by", "model"])[1]
        self.assertIn("gpt-5-codex", text)
        self.assertEqual(run(self.cfg, ["report", "--by", "nope"])[0], 2)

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


if __name__ == "__main__":
    unittest.main()
