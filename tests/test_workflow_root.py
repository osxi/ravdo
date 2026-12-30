"""A project whose workflow lives in another folder (ADR-0009 points 3 and 4, RV-371).

Every project here is a scratch one. The code checkout holds decoys of all that moved out, so a
fallback to it shows as a wrong answer or a changed file.
"""

import contextlib
import io
import json
import os
import shutil
import subprocess
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

import support
from ravdo import (
    adapter,
    adapter_conformance,
    board_backend,
    board_conformance,
    config,
    docs_budget,
    doctor,
    launcher_headless,
    plugins,
    presets,
    records,
    records_conformance,
    records_store,
    telemetry,
)
from ravdo.telemetry import conformance as telemetry_conformance
from ravdo.telemetry import settings, store
from support import slow

FIXTURES = support.REPO / "tests" / "fixtures"
TOML = '[project]\nname = "{name}"\nprefix = "AB"\n[check]\njobs = ["test"]\n[commands]\n'
TASK = """---
id: AB-{n}
title: '[CORE-00{n}] {title}'
status: To Do
labels: []
dependencies: []
milestone: m-1
---

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 It works
<!-- AC:END -->
"""
PROBE = f"""#!{sys.executable}
import json, os, sys
seen = dict(
    cwd=os.getcwd(),
    root=os.environ["RAVDO_ROOT"],
    code=os.environ["RAVDO_CODE_ROOT"],
    config=json.load(open(os.environ["RAVDO_CONFIG"]))["project"]["name"],
)
open(sys.argv[0] + ".log", "w").write(json.dumps(seen))
print(json.dumps(dict(protocol=1, name="probe", verbs=["capabilities"])))
"""


def git(root: Path, *args: str) -> str:
    who = ["-c", "user.name=t", "-c", "user.email=t@example.invalid"]  # privacy-ok
    return subprocess.run(
        ["git", "-C", str(root), *who, *args],
        capture_output=True,
        text=True,
        check=True,
    ).stdout


def stores(root: Path, name: str, n: int) -> None:
    """A ravdo.toml, one task and one proposed record; `name` tells the two folders apart."""
    (root / "ravdo.toml").write_text(TOML.format(name=name) + f'test = "echo {name}; pwd"\n')
    (root / "backlog/tasks").mkdir(parents=True)
    (root / "backlog/milestones").mkdir()
    (root / "backlog/milestones/m-1 - one.md").write_text("---\nid: m-1\ntitle: One\n---\n")
    task = TASK.format(n=n, title=f"{name} task")
    (root / f"backlog/tasks/ab-{n} - {name}.md").write_text(task)
    records.new("adr", f"{name} choice", root, today="2026-01-02")
    (root / "telemetry").mkdir()
    timing = {"id": f"{name}:1", "kind": "timing", "name": name, "seconds": 1.0, "ok": True}
    (root / "telemetry/timings.jsonl").write_text(json.dumps(timing) + "\n")


def project(decoys: bool = True) -> tuple[Path, Path]:
    """(code checkout, workflow folder), not linked yet; built once and copied."""
    built, root = (
        support.template(("project", decoys), lambda at: build(at, decoys)),
        support.mkdtemp(),
    )
    shutil.copytree(built, root / "p", symlinks=True)
    return root / "p/code", root / "p/workflow"


def build(at: Path, decoys: bool) -> None:
    code, workflow = at / "code", at / "workflow"
    code.mkdir(parents=True)
    workflow.mkdir()
    for root in (code, workflow):
        git(root, "init", "-q", "-b", "main")
    (code / ".gitignore").write_text("reports/\n")
    (code / ".ravdo").symlink_to(support.REPO / "framework")
    (code / "src").mkdir()
    (code / "src/a.txt").write_text("a\n")
    if decoys:
        stores(code, "decoy", 9)
    git(code, "add", "-A")
    git(code, "commit", "-qm", "code")
    stores(workflow, "real", 1)


def link(code: Path, value: Path | str) -> None:
    git(code, "config", "--local", "ravdo.workflow", str(value))


class Base(unittest.TestCase):
    def setUp(self):
        self.code, self.workflow = project()

    def ravdo(self, *args: str, cwd: Path | None = None, **extra) -> subprocess.CompletedProcess:
        env = {k: v for k, v in os.environ.items() if not k.startswith("RAVDO_")}
        cwd = cwd or self.code
        return subprocess.run(
            [str(support.REPO / "framework/ravdo"), *args],
            cwd=cwd,
            env={**env, **support.SHARE_OFF, **{k: str(v) for k, v in extra.items()}},
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            timeout=60,
        )

    def ok(self, *args: str, **kw) -> str:
        done = self.ravdo(*args, **kw)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        return done.stdout

    def cfg(self) -> config.Config:
        return config.load(self.code, self.workflow)


class LinkedTest(Base):
    """AC 1: ravdo.toml, the board, records and telemetry come from the linked folder."""

    def reads_the_workflow(self, cwd: Path, **env) -> None:
        self.assertEqual(
            json.loads(self.ok("config", "--json", cwd=cwd, **env))["project"]["name"], "real"
        )
        tasks = self.ok("tasks", cwd=cwd, **env)
        self.assertIn("real task", tasks)
        self.assertNotIn("decoy", tasks)
        ready = self.ok("ready", cwd=cwd, **env)
        self.assertIn("real choice", ready)
        self.assertNotIn("decoy", ready)
        self.assertIn("real", self.ok("telemetry", "report", "--by", "size", cwd=cwd, **env))

    def test_the_local_git_config_links_the_main_checkout_and_its_subfolders(self):
        link(self.code, self.workflow)
        self.reads_the_workflow(self.code)
        self.reads_the_workflow(self.code / "src")

    def test_a_linked_worktree_reads_the_same_folder(self):
        link(self.code, self.workflow)
        tree = support.mkdtemp() / "tree"
        git(self.code, "worktree", "add", "-q", "-b", "feat/ab-1-x", str(tree))
        self.reads_the_workflow(tree)

    def test_the_environment_variable_links_and_wins_over_git_config(self):
        self.reads_the_workflow(self.code, RAVDO_WORKFLOW=self.workflow)
        link(self.code, support.mkdtemp() / "absent")
        self.reads_the_workflow(self.code, RAVDO_WORKFLOW=self.workflow)

    def test_no_ravdo_toml_is_needed_in_the_code_checkout(self):
        self.code, self.workflow = project(decoys=False)
        link(self.code, self.workflow)
        self.reads_the_workflow(self.code / "src")

    def test_a_home_relative_link_is_expanded(self):
        link(self.code, f"~/{self.workflow.name}")
        self.reads_the_workflow(self.code, HOME=self.workflow.parent)

    def test_writes_go_to_the_workflow_and_reports_stay_with_the_code(self):
        link(self.code, self.workflow)
        made = self.ok("records", "new", "cdr", "Second choice").strip()
        self.assertEqual(made, "docs/records/cdr/0001-second-choice.md")
        self.assertTrue((self.workflow / made).is_file())
        self.assertEqual(len(list((self.workflow / "backlog/decisions").glob("*.md"))), 2)
        out = self.ok("test")
        self.assertIn(f"real\n{self.code}", out, "commands run in the code checkout")
        self.assertEqual(len(store.Store(self.workflow).load(store.TIMINGS)), 2)
        self.ok("resume", "--write")
        self.assertTrue((self.code / "reports/resume.md").is_file())
        self.assertFalse((self.workflow / "reports").exists())
        self.assertEqual(git(self.code, "status", "--porcelain"), "")

    def test_check_passes_and_leaves_the_code_checkout_clean(self):
        self.code, self.workflow = project(decoys=False)
        link(self.code, self.workflow)
        (self.workflow / "ravdo.toml").write_text(
            TOML.format(name="real") + 'test = "true"\n[docs_budget]\ncir = 1200\n'
        )
        self.ok("records", "new", "cir", "Slice")
        self.assertIn("All checks passed.", self.ok("check"))
        self.assertTrue((self.code / "reports/check/result.json").is_file())
        self.assertEqual(git(self.code, "status", "--porcelain"), "")

    def test_check_fails_on_a_key_committed_to_the_workflow_repository(self):
        self.code, self.workflow = project(decoys=False)
        link(self.code, self.workflow)
        key = "sk-" + "a" * 30
        (self.workflow / "notes.md").write_text(f"{key}\n")
        git(self.workflow, "add", "notes.md")
        git(self.workflow, "commit", "-qm", "notes")
        done = self.ravdo("check")
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertIn(f"{self.workflow}/notes.md:1: possible API key", done.stdout)
        self.assertIn("FAILED: privacy scan", done.stdout)
        self.assertNotIn(key, done.stdout + done.stderr)

    def test_the_board_cli_runs_in_the_workflow_folder(self):
        link(self.code, self.workflow)
        cli = f"{sys.executable} -c 'import os; print(os.getcwd())'"
        self.assertEqual(self.ok("backlog", RAVDO_BACKLOG_CLI=cli).strip(), str(self.workflow))

    def test_project_plugins_and_relative_paths_come_from_the_workflow(self):
        link(self.code, self.workflow)
        for root, says in ((self.code, "decoy"), (self.workflow, "real")):
            for rel in (".ravdo-plugins/ravdo-hello", "tools/scan"):
                (root / rel).parent.mkdir(exist_ok=True)
                (root / rel).write_text(f'#!/bin/sh\necho "{says} $RAVDO_ROOT $RAVDO_CODE_ROOT"\n')
                (root / rel).chmod(0o755)
        with (self.workflow / "ravdo.toml").open("a") as fh:
            fh.write('[commands.override]\nscan = "tools/scan"\n')
        for cmd in ("hello", "scan"):  # a command works on the code
            self.assertEqual(self.ok(cmd).strip(), f"real {self.code} {self.code}")


class MissingTest(Base):
    """AC 3: a configured link that cannot be used is one message, never a fallback."""

    def refused(self, *args: str, **env) -> str:
        before = adapter_conformance.tree(self.code)
        done = self.ravdo(*args, **env)
        self.assertEqual((done.returncode, done.stdout), (1, ""), done.stderr)
        self.assertEqual(len(done.stderr.strip().splitlines()), 1, done.stderr)
        self.assertIn("git config ravdo.workflow", done.stderr)
        self.assertIn("RAVDO_WORKFLOW", done.stderr)
        self.assertEqual(adapter_conformance.tree(self.code), before)
        return done.stderr

    def test_a_missing_folder_fails_every_project_command_with_one_message(self):
        gone = self.workflow.parent / "gone"
        link(self.code, gone)
        for args in (["ready"], ["check"], ["config"], ["records", "check"], ["doctor"], ["x"]):
            with self.subTest(args=args):
                self.assertIn(str(gone), self.refused(*args))
        self.ok("version")

    def test_an_unusable_value_is_refused_from_either_source(self):
        bare = support.mkdtemp()
        for value, why in (
            (bare, "no ravdo.toml"),
            ("../workflow", "absolute"),
            ("~no-such-user-here/workflow", "absolute"),
            (self.workflow / "ravdo.toml", "not a folder"),
        ):
            with self.subTest(value=value):
                self.assertIn(why, self.refused("ready", RAVDO_WORKFLOW=value))
                link(self.code, value)
                self.assertIn(why, self.refused("ready"))
        link(self.code, "")
        self.assertIn("empty", self.refused("ready"))

    def test_a_clone_without_the_link_is_told_how_to_set_it(self):
        self.code, _ = project(decoys=False)
        done = self.ravdo("ready")
        self.assertEqual(done.returncode, 1)
        self.assertIn("no ravdo.toml here or above", done.stderr)
        self.assertIn("git config ravdo.workflow", done.stderr)


class UnlinkedTest(Base):
    """AC 4: without a link the project folder is both roots."""

    def test_both_roots_are_the_project(self):
        self.assertIn("decoy task", self.ok("tasks"))
        cfg = config.load(self.code)
        self.assertEqual((cfg.root, cfg.workflow, cfg.linked), (self.code, self.code, False))
        with plugins.protocol_env(cfg) as env:
            self.assertEqual((env["RAVDO_ROOT"], env["RAVDO_CODE_ROOT"]), (str(self.code),) * 2)

    def test_a_global_git_setting_links_nothing(self):
        home = support.mkdtemp()
        (home / ".gitconfig").write_text(f"[ravdo]\n\tworkflow = {self.workflow}\n")
        self.assertIn(
            "decoy task", self.ok("tasks", HOME=home, GIT_CONFIG_GLOBAL=home / ".gitconfig")
        )

    def test_outside_a_project_the_message_does_not_mention_the_link(self):
        done = self.ravdo("ready", cwd=support.mkdtemp())
        self.assertEqual(
            done.stderr, "ravdo: no ravdo.toml here or above (run init first)\n", done.stdout
        )


class AdapterTest(Base):
    """AC 2: the three stores run on the workflow root and are told the code root."""

    def probe(self, seam: str) -> dict:
        exe = support.mkdtemp() / "probe"
        exe.write_text(PROBE)
        exe.chmod(0o755)
        adapter.resolve(self.cfg(), seam, str(exe)).capabilities()
        return json.loads(exe.with_name("probe.log").read_text())

    def test_stores_get_the_workflow_as_root_and_other_seams_the_code(self):
        for seam in ("board", "records", "telemetry"):
            with self.subTest(seam=seam):
                self.assertEqual(
                    self.probe(seam),
                    {
                        "cwd": str(self.workflow),
                        "root": str(self.workflow),
                        "code": str(self.code),
                        "config": "real",
                    },
                )
        found = self.probe("check")
        self.assertEqual((found["cwd"], found["root"], found["code"]), (str(self.code),) * 3)

    def test_bundled_executables_answer_as_the_in_process_stores_do(self):
        cfg = self.cfg()
        board = board_backend.resolve(cfg)
        wire = board_backend.Backend(cfg, board.name, board.path)
        self.assertEqual(wire.call("list"), board.call("list"))
        self.assertEqual([t["id"] for t in board.call("list")["tasks"]], ["AB-1"])
        kept = records_store.resolve(cfg)
        wire = records_store.Store(cfg, kept.name, kept.path)
        self.assertEqual(wire.call("list"), kept.call("list"))
        self.assertEqual(kept.call("list")["records"][0]["title"], "ADR-0001: real choice")
        db = store.resolve(cfg)
        wire = store.AdapterStore(cfg, db.name, db.path)
        self.assertEqual(wire.load(store.TIMINGS), db.load(store.TIMINGS))
        self.assertEqual(list(db.load(store.TIMINGS)), ["real:1"])

    def test_a_nested_ravdo_finds_the_code_root_again(self):
        link(self.code, self.workflow)
        both = {"RAVDO_ROOT": self.workflow, "RAVDO_CODE_ROOT": self.code}
        self.assertIn(f"real\n{self.code}", self.ok("test", cwd=self.workflow, **both))
        other, _ = project()  # a RAVDO_ROOT set on purpose wins over an inherited code root
        moved = {**both, "RAVDO_ROOT": other}
        self.assertIn(f"decoy\n{other}", self.ok("test", cwd=self.workflow, **moved))

    def test_a_headless_worker_does_not_inherit_the_code_root(self):
        with patch.dict(os.environ, {"RAVDO_CODE_ROOT": "x", "RAVDO_WORKFLOW": "/y"}):
            env = launcher_headless.environment()
        self.assertNotIn("RAVDO_CODE_ROOT", env)
        self.assertEqual(env["RAVDO_WORKFLOW"], "/y")


class ConformanceTest(Base):
    """AC 2: the suites hand every store two folders and watch the code one."""

    def passes(self, results) -> None:
        self.assertEqual([r for r in results if not r[1]], [], results)
        self.assertIn("the code root is left alone", [name for name, _, _ in results])

    def quiet(self, run, spec: str, *writes: str) -> list:
        """The checks named `writes` and the one of the code root, as a linked project runs them;
        the real workflow must not change. The complete suite of each store runs in the tests of
        that store."""
        before = adapter_conformance.tree(self.workflow)
        with (
            patch.dict(os.environ, {"RAVDO_WORKFLOW": str(self.workflow)}),
            support.only_check(*writes, "the code root is left alone"),
        ):
            results = run(spec, self.cfg())
        self.assertEqual(adapter_conformance.tree(self.workflow), before)
        return results

    @slow  # test_telemetry_store runs this suite in the fast run too
    def test_bundled_telemetry_store(self):
        self.passes(self.quiet(telemetry_conformance.run, "jsonl", "append in each collection"))

    @slow
    def test_bundled_records_store(self):
        writes = ("create metadata and body", "sync and idempotence")
        self.passes(self.quiet(records_conformance.run, "markdown-files", *writes))

    @slow
    def test_bundled_boards(self):
        writes = ("init", "milestones", "create", "records-sync")
        with patch.dict(os.environ, {"RAVDO_BACKLOG_CLI": str(FIXTURES / "fake-backlog")}):
            for name in ("backlog-md", "flat-files", "sqlite"):
                with self.subTest(board=name):
                    self.passes(self.quiet(board_conformance.run, name, *writes))

    def test_a_store_that_writes_to_the_code_root_fails(self):
        bad = support.mkdtemp() / "bad"
        real = plugins.BUNDLED / "ravdo-telemetry-jsonl"
        bad.write_text(f'#!/bin/sh\ntouch "$RAVDO_CODE_ROOT/stray"\nexec "{real}" "$@"\n')
        bad.chmod(0o755)
        with adapter_conformance.two_roots("ravdo-test-") as (code, workflow):
            cfg = config.Config(code, config.DEFAULTS, workflow)
            suite = adapter_conformance.Suite(store.AdapterStore(cfg, "bad", bad))
            adapter_conformance.last(suite)
        failed = [name for name, ok, _ in suite.results if not ok]
        self.assertEqual(failed, ["the code root is left alone"])

    def test_a_relative_adapter_is_resolved_in_the_workflow(self):
        (self.workflow / "tools").mkdir()
        shutil.copy2(FIXTURES / "ravdo-telemetry-synthetic", self.workflow / "tools/store")
        found = store.resolve(self.cfg().having({"telemetry": {"store": "tools/store"}}))
        self.assertEqual(found.path, self.workflow / "tools/store")
        self.assertEqual(found.load(store.TIMINGS), {})  # it also asserts its cwd is RAVDO_ROOT


class ConsumerTest(Base):
    def test_the_docs_budget_reads_both_folders_and_keeps_its_baseline_in_the_workflow(self):
        records.new("cir", "Long slice", self.cfg(), body="word " * 30)
        (self.code / "AGENTS.md").write_text("word " * 30)
        cfg = self.cfg().having({"docs_budget": {"entry": 20, "cir": 20}})
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(docs_budget.main(cfg), 1)
            self.assertEqual(docs_budget.main(cfg, ["--baseline"]), 0)
        self.assertIn("AGENTS.md: 30 words", out.getvalue())
        self.assertIn("docs/records/cir/0001-long-slice.md: ", out.getvalue())
        self.assertTrue((self.workflow / docs_budget.BASELINE).is_file())
        self.assertFalse((self.code / docs_budget.BASELINE).exists())

    def test_doctor_checks_the_workflow_config_and_names_the_folder(self):
        with (self.workflow / "ravdo.toml").open("a") as fh:
            fh.write("[surprise]\nx = 1\n")
        out = io.StringIO()
        with contextlib.redirect_stdout(out), patch.object(doctor, "npx_problem", return_value=""):
            doctor.main(self.cfg(), args=["--offline"])
        self.assertIn("unknown key [surprise]", out.getvalue())
        self.assertIn(f"workflow folder {self.workflow}", out.getvalue())

    def test_the_recorded_preset_is_read_from_the_workflow(self):
        toml = self.workflow / "ravdo.toml"
        toml.write_text(presets.header("node") + toml.read_text())
        self.assertEqual(presets.selected(self.cfg()), "node")

    def test_a_store_without_files_renders_its_views_where_the_board_looks(self):
        fixture = FIXTURES / "ravdo-records-synthetic"
        cfg = self.cfg().having({"records": {"store": str(fixture)}})
        records.new("adr", "Synthetic choice", cfg)
        self.assertEqual(records.validate(cfg), [])
        views = list((self.workflow / "reports/records").glob("*.md"))
        self.assertEqual(len(views), 1)
        self.assertFalse((self.code / "reports").exists())

    def test_harvest_takes_no_timings_from_the_code_checkouts(self):
        out, logs = io.StringIO(), support.mkdtemp()
        with contextlib.redirect_stdout(out):
            rc = telemetry.main(
                ["harvest", "--all"], self.cfg(), claude=logs / "claude", codex=logs / "codex"
            )
        self.assertEqual(rc, 0)
        self.assertNotIn("imported", out.getvalue())
        self.assertEqual(list(store.resolve(self.cfg()).load(store.TIMINGS)), ["real:1"])

    def test_attempts_take_their_task_facts_from_the_linked_board(self):
        text = TASK.format(n=1, title="real task").replace("labels: []", "labels:\n  - size-M")
        (self.workflow / "backlog/tasks/ab-1 - real.md").write_text(text)
        self.assertEqual(settings.load(self.cfg()).task_meta("AB-1")["size"], "M")


if __name__ == "__main__":
    unittest.main()
