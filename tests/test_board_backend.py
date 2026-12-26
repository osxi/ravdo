"""The board backend seam (ADR-0006): resolution, the bundled backlog-md backend, conformance."""

import contextlib
import io
import os
import subprocess
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

import support
from ravdo import backlog_md, board, board_backend, board_conformance, config

FIXTURES = Path(__file__).resolve().parent / "fixtures"
REFERENCE = FIXTURES / "ravdo-board-reference"
FAKE_CLI = {"RAVDO_BACKLOG_CLI": str(FIXTURES / "fake-backlog")}


def project(toml: str = "") -> Path:
    root = support.mkdtemp().resolve()
    (root / "ravdo.toml").write_text('[project]\nname = "demo"\nprefix = "AB"\n' + toml)
    return root


def ravdo(root: Path, *args: str) -> subprocess.CompletedProcess:
    env = {k: v for k, v in os.environ.items() if k not in ("RAVDO_ROOT", "RAVDO_JOBS")}
    return subprocess.run(
        [str(support.REPO / ".ravdo" / "ravdo"), *args],
        cwd=root,
        env=env,
        capture_output=True,
        text=True,
        timeout=60,
    )


class ResolveTest(unittest.TestCase):
    def test_the_default_is_the_bundled_backlog_md_backend_with_no_configuration(self):
        backend = board_backend.resolve(config.load(project()))
        self.assertEqual(backend.name, "backlog-md")
        self.assertEqual(board_backend.for_root(support.mkdtemp()).name, "backlog-md")

    def test_a_name_resolves_to_ravdo_board_name_in_the_plugin_lookup(self):
        root = project('[board]\nbackend = "ref"\n')
        (root / ".ravdo-plugins").mkdir()
        (root / ".ravdo-plugins/ravdo-board-ref").symlink_to(REFERENCE)
        backend = board_backend.resolve(config.load(root))
        self.assertEqual(
            (backend.name, backend.path), ("ref", root / ".ravdo-plugins/ravdo-board-ref")
        )
        self.assertEqual(backend.call("capabilities")["name"], "reference")

    def test_a_path_resolves_relative_to_the_project_root(self):
        root = project('[board]\nbackend = "tools/board"\n')
        (root / "tools").mkdir()
        (root / "tools/board").symlink_to(REFERENCE)
        self.assertEqual(board_backend.resolve(config.load(root)).path, root / "tools/board")

    def test_an_unknown_backend_is_an_error_naming_where_it_looked(self):
        with self.assertRaises(board_backend.BackendError) as caught:
            board_backend.resolve(config.load(project('[board]\nbackend = "nope"\n')))
        self.assertIn("ravdo-board-nope", str(caught.exception))

    def test_a_failing_verb_raises_with_the_backend_message(self):
        root = project(f'[board]\nbackend = "{REFERENCE}"\n')
        backend = board_backend.resolve(config.load(root))
        with self.assertRaises(board_backend.BackendError) as caught:
            backend.call("get", "AB-99")
        self.assertIn("no task", str(caught.exception))


class BacklogMdShapeTest(unittest.TestCase):
    def test_tasks_come_back_in_the_normalized_shape(self):
        root = support.mkdtemp()
        (root / "backlog/tasks").mkdir(parents=True)
        (root / "backlog/tasks/ab-3 - t.md").write_text(
            "---\nid: AB-3\ntitle: '[X-1] Thing'\nstatus: In Progress\n"
            "priority: high\nmilestone: m-2\n"
            "labels:\n  - lane-core\n  - size-M\ndependencies:\n  - AB-1\n---\n\n"
            "## Description\n\nWords\n\n"
            "## Acceptance Criteria\n<!-- AC:BEGIN -->\n"
            "- [x] #1 First\n- [ ] #2 Second\n<!-- AC:END -->\n"
        )
        got = board_backend.for_root(root).call("get", "ab-3")
        task = got["task"]
        self.assertEqual(got["path"], "backlog/tasks/ab-3 - t.md")
        self.assertEqual(set(task), set(board_backend.FIELDS))
        self.assertEqual(
            {
                k: task[k]
                for k in ("id", "status", "lane", "size", "priority", "milestone", "dependencies")
            },
            {
                "id": "AB-3",
                "status": "In Progress",
                "lane": "core",
                "size": "M",
                "priority": "high",
                "milestone": "m-2",
                "dependencies": ["AB-1"],
            },
        )
        self.assertEqual(
            task["criteria"], [{"text": "First", "done": True}, {"text": "Second", "done": False}]
        )
        self.assertIn("Words", task["body"])

    def test_board_load_is_the_normalized_list(self):
        loaded = board.load(support.REPO)
        self.assertTrue(all(set(t) == set(board_backend.FIELDS) for t in loaded.values()))


class ConformanceTest(unittest.TestCase):
    def assertConforms(self, spec: str, env: dict | None = None):
        with patch.dict(os.environ, env or {}):
            results = board_conformance.run(spec)
        failed = [f"{name}: {detail}" for name, ok, detail in results if not ok]
        self.assertEqual(failed, [])
        self.assertGreaterEqual(len(results), 10)
        return [name for name, _, _ in results]

    @support.slow
    def test_backlog_md_conforms(self):
        self.assertConforms("backlog-md", FAKE_CLI)

    def test_the_reference_backend_conforms_to_the_board_checks_and_the_shared_ones(self):
        names = self.assertConforms(str(REFERENCE))
        self.assertEqual(names[0], "capabilities")
        self.assertEqual(
            names[-3:],
            ["capabilities change nothing", "unknown verb", "the code root is left alone"],
        )
        self.assertIn("concurrent creates of one roadmap id", names)

    @support.slow
    def test_an_unsafe_advertised_path_fails_the_suite(self):
        bad = ("/synthetic/board", "../outside")  # one run names both
        spec = support.advertising(REFERENCE, ["backlog", *bad])
        with support.only_check("advertised paths"):
            results = board_conformance.run(str(spec))
        failed = {name: detail for name, ok, detail in results if not ok}
        self.assertEqual(list(failed), ["advertised paths"])
        for path in bad:
            self.assertIn(repr(path), failed["advertised paths"])

    def test_a_broken_backend_fails_the_suite(self):
        root = support.mkdtemp()
        broken = root / "ravdo-board-broken"
        broken.write_text('#!/bin/sh\necho "{}"\n')
        broken.chmod(0o755)
        results = board_conformance.run(str(broken))
        self.assertTrue(any(not ok for _, ok, _ in results))

    def test_the_suite_runs_from_the_cli(self):
        out = ravdo(project(), "board", "conformance", str(REFERENCE))
        self.assertEqual(out.returncode, 0, out.stdout + out.stderr)
        self.assertIn("conformance: all", out.stdout)


@support.slow
class ConformanceVersionFileTest(unittest.TestCase):
    """A fake asdf shim on PATH: `npx` runs only under a .tool-versions that names its Node."""

    SHIM = f"""#!{sys.executable}
import os, sys
from pathlib import Path

for folder in (Path.cwd(), *Path.cwd().parents):
    pins = folder / ".tool-versions"
    if pins.is_file() and "nodejs 99.0.0" in pins.read_text().splitlines():
        cli = {str(FIXTURES / "fake-backlog")!r}
        os.execv(sys.executable, [sys.executable, cli, *sys.argv[3:]])  # drop --yes backlog.md@x
print("No version is set for command npx", file=sys.stderr)
sys.exit(126)
"""

    def conformance(self, pins: str | None) -> subprocess.CompletedProcess:
        root = project()
        if pins:
            (root / ".tool-versions").write_text(pins)
        shims = support.mkdtemp()
        (shims / "npx").write_text(self.SHIM)
        (shims / "npx").chmod(0o755)
        (shims / "python3").symlink_to(sys.executable)  # not this machine's version manager
        path = f"{shims}{os.pathsep}{os.environ['PATH']}"
        with patch.dict(os.environ, {"PATH": path}):
            os.environ.pop("RAVDO_BACKLOG_CLI", None)
            os.environ.pop("ASDF_NODEJS_VERSION", None)
            return ravdo(root, "board", "conformance", "backlog-md")

    def test_backlog_md_gets_node_from_the_project_tool_versions(self):
        out = self.conformance("nodejs 99.0.0\n")
        self.assertEqual(out.returncode, 0, out.stdout + out.stderr)
        self.assertIn("conformance: all", out.stdout)

    def test_without_tool_versions_the_shim_refuses(self):
        out = self.conformance(None)
        self.assertEqual(out.returncode, 1, out.stdout + out.stderr)
        self.assertIn("No version is set", out.stdout)


class SwitchBackendTest(unittest.TestCase):
    def test_ready_follows_the_configured_backend_with_no_core_edits(self):
        root = project(f'[board]\nbackend = "{REFERENCE}"\n')
        backend = board_backend.resolve(config.load(root))
        backend.call("init", payload={"name": "demo", "prefix": "AB"})
        first = backend.call(
            "create",
            payload={
                "title": "[X-1] From the reference",
                "milestone": "m-1",
                "labels": ["lane-core"],
                "criteria": ["c"],
                "priority": "high",
            },
        )
        backend.call(
            "create",
            payload={
                "title": "[X-2] Waits",
                "milestone": "m-1",
                "criteria": ["c"],
                "dependencies": [first["task"]["id"]],
            },
        )
        out = ravdo(root, "ready")
        self.assertEqual(out.returncode, 0, out.stdout + out.stderr)
        self.assertIn("AB-1  high   core           [X-1] From the reference", out.stdout)
        self.assertNotIn("[X-2]", out.stdout)
        self.assertIn("1 ready, 0 in progress, 0/2 done", out.stdout)

    def counting_backend(self, root: Path, refuse: str = "") -> Path:
        """A wrapper that logs each process start, then runs the reference backend.

        It refuses the verbs named in `refuse`.
        """
        wrapper = root / "counting-board"
        wrapper.write_text(
            "#!/bin/sh\n"
            f'echo "$1" >> "{root}/starts.log"\n'
            f'if [ "$1" = "{refuse}" ]; then echo \'{{"error": "unknown verb"}}\'; exit 1; fi\n'
            f'exec "{REFERENCE}" "$@"\n'
        )
        wrapper.chmod(0o755)
        return wrapper

    def starts(self, root: Path) -> list[str]:
        return (root / "starts.log").read_text().split()

    def test_ready_starts_one_backend_process(self):
        root = project()
        wrapper = self.counting_backend(root)
        (root / "ravdo.toml").write_text(
            (root / "ravdo.toml").read_text() + f'[board]\nbackend = "{wrapper}"\n'
        )
        backend = board_backend.resolve(config.load(root))
        backend.call("init", payload={"name": "demo", "prefix": "AB"})
        backend.call(
            "create", payload={"title": "[X-1] One", "milestone": "m-1", "criteria": ["c"]}
        )
        (root / "starts.log").unlink()
        out = ravdo(root, "ready")
        self.assertEqual(out.returncode, 0, out.stdout + out.stderr)
        self.assertIn("1 ready, 0 in progress, 0/1 done", out.stdout)
        self.assertEqual(self.starts(root), ["snapshot"])

    def test_ready_falls_back_when_the_backend_has_no_snapshot(self):
        root = project()
        wrapper = self.counting_backend(root, refuse="snapshot")
        (root / "ravdo.toml").write_text(
            (root / "ravdo.toml").read_text() + f'[board]\nbackend = "{wrapper}"\n'
        )
        backend = board_backend.resolve(config.load(root))
        backend.call("init", payload={"name": "demo", "prefix": "AB"})
        backend.call(
            "create", payload={"title": "[X-1] One", "milestone": "m-1", "criteria": ["c"]}
        )
        (root / "starts.log").unlink()
        out = ravdo(root, "ready")
        self.assertEqual(out.returncode, 0, out.stdout + out.stderr)
        self.assertIn("1 ready, 0 in progress, 0/1 done", out.stdout)
        self.assertEqual(self.starts(root), ["snapshot", "list", "milestones", "validate"])

    def test_backlog_passthrough_needs_a_backend_that_offers_one(self):
        out = ravdo(project(f'[board]\nbackend = "{REFERENCE}"\n'), "backlog", "task", "list")
        self.assertEqual(out.returncode, 1)
        self.assertIn("has no CLI passthrough", out.stderr)


class TelemetryTaskMetaTest(unittest.TestCase):
    def test_category_and_size_come_from_the_backend(self):
        from ravdo.telemetry import settings

        root = project(
            f'[board]\nbackend = "{REFERENCE}"\n[board.roadmap_categories]\nCORE = "core"\n'
        )
        cfg = config.load(root)
        made = board_backend.resolve(cfg).call(
            "create", payload={"title": "[CORE-001] Thing", "labels": ["size-M"], "criteria": ["c"]}
        )
        meta = settings.load(cfg).task_meta(made["task"]["id"])
        self.assertEqual((meta["category"], meta["size"]), ("CORE", "M"))


class BacklogMdCreateVerbTest(unittest.TestCase):
    def test_create_verb_passes_fields_to_the_cli_under_the_lock(self):
        root = support.mkdtemp()
        with patch.dict(os.environ, FAKE_CLI), contextlib.redirect_stdout(io.StringIO()):
            backend = board_backend.for_root(root)
            backend.call("init", payload={"name": "demo", "prefix": "AB"})
            made = backend.call(
                "create",
                payload={
                    "title": "[X-1] New",
                    "labels": ["lane-docs"],
                    "milestone": "m-1",
                    "criteria": ["Works"],
                },
            )["task"]
        self.assertEqual((made["id"], made["lane"], made["milestone"]), ("AB-1", "docs", "m-1"))
        self.assertEqual(made["criteria"], [{"text": "Works", "done": False}])
        self.assertFalse((root / "backlog" / backlog_md.LOCK).exists())


if __name__ == "__main__":
    unittest.main()
