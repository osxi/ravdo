"""The shared adapter transport and conformance harness (ADR-0007), for named and path adapters."""

import os
import time
import unittest
from pathlib import Path
from unittest.mock import patch

import support  # noqa: F401
from ravdo import (
    adapter,
    adapter_conformance,
    board,
    board_backend,
    board_conformance,
    config,
    plugins,
)
from support import slow

FIXTURE = Path(__file__).resolve().parent / "fixtures" / "ravdo-adapter-fixture"
REQUIRED = ("capabilities", "echo")
BROKEN = ("nojson", "twoobjects", "array", "noerror", "exit3", "signal")


def project(toml: str = "") -> Path:
    root = support.mkdtemp().resolve()
    (root / "ravdo.toml").write_text('[project]\nname = "demo"\nprefix = "AB"\n' + toml)
    return root


def install(root: Path, seam: str, mode: str) -> None:
    """A named adapter: ravdo-<seam>-<mode> in the project plugin directory."""
    (root / ".ravdo-plugins").mkdir(exist_ok=True)
    (root / f".ravdo-plugins/ravdo-{seam}-{mode}").symlink_to(FIXTURE)


def tool(root: Path, mode: str) -> str:
    """An explicit-path adapter, relative to the project root."""
    (root / "tools").mkdir(exist_ok=True)
    (root / f"tools/adapter-{mode}").symlink_to(FIXTURE)
    return f"tools/adapter-{mode}"


def specs(root: Path, seam: str, mode: str) -> list[str]:
    """The same fixture selected both ways: by name and by explicit path."""
    install(root, seam, mode)
    return [mode, tool(root, mode)]


def synthetic(root: Path, spec: str, **kw) -> adapter.Adapter:
    return adapter.resolve(config.load(root), "synthetic", spec, required=REQUIRED, **kw)


class TransportTest(unittest.TestCase):
    def test_a_good_adapter_gets_the_protocol_environment_in_the_project_root(self):
        root = project()
        for spec in specs(root, "synthetic", "good"):
            with self.subTest(spec=spec):
                got = synthetic(root, spec).call("echo", "one", payload={"k": "v"})
                self.assertEqual((got["args"], got["payload"]), (["one"], {"k": "v"}))
                self.assertEqual((got["cwd"], got["root"]), (str(root), str(root)))
                self.assertEqual((got["protocol"], got["project"]), ("1", "demo"))
                self.assertFalse(Path(got["config"]).exists(), "RAVDO_CONFIG must be removed")

    def test_capabilities_are_validated_and_negotiated(self):
        root = project()
        for spec in specs(root, "synthetic", "good"):
            with self.subTest(spec=spec):
                found = synthetic(root, spec)
                self.assertEqual(found.capabilities()["name"], "synthetic")
                self.assertTrue(found.has("echo"))
                self.assertFalse(found.has("publish"))

    def test_an_unadvertised_verb_is_refused_before_it_is_sent(self):
        root = project()
        found = synthetic(root, specs(root, "synthetic", "good")[0])
        with self.assertRaises(adapter.AdapterError) as caught:
            found.call("publish")
        self.assertEqual(caught.exception.code, "unsupported-verb")
        self.assertIn("synthetic adapter good: publish", str(caught.exception))

    def test_bad_capabilities_prevent_use(self):
        for mode, words in (
            ("proto2", "protocol 2"),
            ("capsbad", "verbs"),
            ("noverbs", "echo"),
        ):
            root = project()
            for spec in specs(root, "synthetic", mode):
                with self.subTest(mode=mode, spec=spec):
                    with self.assertRaises(adapter.AdapterError) as caught:
                        synthetic(root, spec).call("echo")
                    message = str(caught.exception)
                    self.assertIn("synthetic adapter", message)
                    self.assertIn("capabilities", message)
                    self.assertIn(words, message)

    def test_broken_output_and_exits_are_host_errors_naming_seam_and_verb(self):
        for mode in BROKEN:
            root = project()
            for spec in specs(root, "synthetic", mode):
                with self.subTest(mode=mode, spec=spec):
                    found = synthetic(root, spec, negotiate=False)
                    with self.assertRaises(adapter.AdapterError) as caught:
                        found.call("echo")
                    self.assertIn(f"synthetic adapter {spec}: echo:", str(caught.exception))
                    self.assertEqual(
                        (caught.exception.seam, caught.exception.verb), ("synthetic", "echo")
                    )

    def test_an_adapter_error_keeps_its_message_and_code(self):
        root = project()
        found = synthetic(root, specs(root, "synthetic", "coded")[0], negotiate=False)
        with self.assertRaises(adapter.AdapterError) as caught:
            found.call("echo")
        self.assertIn("no such thing", str(caught.exception))
        self.assertEqual(caught.exception.code, "not-found")

    def test_a_hung_adapter_times_out_and_its_children_are_killed(self):
        root = project()
        found = synthetic(root, specs(root, "synthetic", "orphan")[0], negotiate=False, timeout=1)
        start = time.monotonic()
        with self.assertRaises(adapter.AdapterError) as caught:
            found.call("echo")
        self.assertLess(time.monotonic() - start, 5)
        self.assertIn("timed out", str(caught.exception))
        pid = int((root / "orphan.pid").read_text())
        deadline = time.monotonic() + 5
        while time.monotonic() < deadline:
            try:
                os.kill(pid, 0)
            except ProcessLookupError:
                break
            time.sleep(0.05)
        else:
            self.fail(f"child {pid} outlived the timeout")


class NoFallbackTest(unittest.TestCase):
    def test_a_missing_named_adapter_is_an_error_naming_where_it_looked(self):
        with self.assertRaises(adapter.AdapterError) as caught:
            synthetic(project(), "absent")
        self.assertIn("ravdo-synthetic-absent", str(caught.exception))
        self.assertEqual(caught.exception.code, "unavailable")

    def test_a_missing_path_is_an_error_not_another_backend(self):
        with self.assertRaises(adapter.AdapterError) as caught:
            synthetic(project(), "tools/absent").call("echo")
        self.assertIn("tools/absent", str(caught.exception))

    def select_board(self, root: Path, spec: str) -> None:
        (root / "ravdo.toml").write_text(
            f'[project]\nname = "demo"\nprefix = "AB"\n[board]\nbackend = "{spec}"\n'
        )

    def test_a_broken_board_backend_fails_instead_of_reading_another_board(self):
        root = project()
        for spec in specs(root, "board", "nojson"):
            with self.subTest(spec=spec):
                self.select_board(root, spec)
                with self.assertRaises(board_backend.BackendError):
                    board.load(root)

    def test_a_board_backend_on_another_protocol_is_refused_where_capabilities_are_read(self):
        root = project()
        for spec in specs(root, "board", "proto2"):
            with self.subTest(spec=spec):
                self.select_board(root, spec)
                backend = board_backend.resolve(config.load(root))
                with self.assertRaises(board_backend.BackendError) as caught:
                    backend.has("init")
                self.assertIn("protocol 2", str(caught.exception))

    def test_discovery_prefers_the_project_then_bundled_then_path(self):
        root = project()
        install(root, "synthetic", "good")
        bundled, on_path = support.mkdtemp(), support.mkdtemp()
        for folder, names in (
            (bundled, ("good", "bundled")),
            (on_path, ("good", "bundled", "onpath")),
        ):
            for name in names:
                (folder / f"ravdo-synthetic-{name}").symlink_to(FIXTURE)
        path = f"{on_path}{os.pathsep}{os.environ['PATH']}"
        with patch.object(plugins, "BUNDLED", bundled), patch.dict(os.environ, {"PATH": path}):
            self.assertEqual(
                synthetic(root, "good").path, root / ".ravdo-plugins/ravdo-synthetic-good"
            )
            self.assertEqual(synthetic(root, "bundled").path, bundled / "ravdo-synthetic-bundled")
            self.assertEqual(synthetic(root, "onpath").path, on_path / "ravdo-synthetic-onpath")


class BoardTransportTest(unittest.TestCase):
    def test_board_backends_use_the_shared_transport(self):
        root = project()
        for spec in specs(root, "board", "exit3"):
            with self.subTest(spec=spec):
                cfg = config.load(root)
                cfg = config.Config(root, config.merge(cfg.data, {"board": {"backend": spec}}))
                with self.assertRaises(adapter.AdapterError) as caught:
                    board_backend.resolve(cfg).call("list")
                self.assertIn(f"board backend {spec}: list: exited 3", str(caught.exception))
                self.assertIsInstance(caught.exception, board_backend.BackendError)

    def test_board_calls_have_a_bounded_timeout(self):
        root = project()
        cfg = config.load(root)
        spec = specs(root, "board", "hang")[1]
        cfg = config.Config(root, config.merge(cfg.data, {"board": {"backend": spec}}))
        with patch.object(board_backend, "TIMEOUT", 1):
            start = time.monotonic()
            with self.assertRaises(board_backend.BackendError) as caught:
                board_backend.resolve(cfg).call("list")
        self.assertLess(time.monotonic() - start, 5)
        self.assertIn("timed out", str(caught.exception))

    def test_board_conformance_keeps_its_checks_and_adds_the_shared_ones(self):
        reference = FIXTURE.parent / "ravdo-board-reference"
        results = board_conformance.run(str(reference))
        names = [name for name, _, _ in results]
        self.assertEqual(names[0], "capabilities")
        self.assertEqual(
            names[-3:],
            ["capabilities change nothing", "unknown verb", "the code root is left alone"],
        )
        self.assertIn("concurrent creates of one roadmap id", names)
        self.assertEqual([n for n, ok, _ in results if not ok], [])


class SharedConformanceTest(unittest.TestCase):
    def failures(self, spec: str, cfg: config.Config) -> list[str]:
        results = adapter_conformance.run("synthetic", spec, cfg, required=REQUIRED)
        self.assertGreaterEqual(len(results), 3)
        return [f"{name}: {detail}" for name, ok, detail in results if not ok]

    def test_named_and_path_adapters_pass_the_shared_suite(self):
        root = project()
        for spec in specs(root, "synthetic", "good"):
            with self.subTest(spec=spec):
                self.assertEqual(self.failures(spec, config.load(root)), [])

    @slow
    def test_misbehaving_adapters_fail_the_shared_suite(self):
        for mode in ("proto2", "capsbad", "noverbs", *BROKEN):
            root = project()
            for spec in specs(root, "synthetic", mode):
                with self.subTest(mode=mode, spec=spec):
                    self.assertNotEqual(self.failures(spec, config.load(root)), [])

    def test_a_missing_adapter_fails_the_suite_instead_of_testing_another(self):
        with self.assertRaises(adapter.AdapterError):
            adapter_conformance.run("synthetic", "absent", config.load(project()))


if __name__ == "__main__":
    unittest.main()
