"""The cli-bridge board backend, the backend SDK and the worked examples (RV-46)."""

import json
import os
import shutil
import subprocess
import unittest
from pathlib import Path

import support
from ravdo import board_backend, board_conformance, config

EXAMPLES = support.REPO / "framework" / "examples" / "board"
SHELL = EXAMPLES / "shell-board"
PYTHON = EXAMPLES / "python-board"
VERBS = (
    "list",
    "get",
    "create",
    "update-status",
    "validate",
    "milestones",
    "records-sync",
    "init",
    "snapshot",
)


def project(toml: str = "") -> Path:
    root = support.mkdtemp().resolve()
    (root / "ravdo.toml").write_text('[project]\nname = "demo"\nprefix = "AB"\n' + toml)
    return root


def mapping(command: str, verbs=VERBS) -> str:
    return '[board]\nbackend = "cli-bridge"\n[board.cli]\n' + "".join(
        f'{v} = "{command} {v}"\n' for v in verbs
    )


def bridge(toml: str) -> board_backend.Backend:
    return board_backend.resolve(config.load(project(toml)))


@unittest.skipUnless(shutil.which("jq"), "the shell example needs jq")
class ShellExampleTest(unittest.TestCase):
    def test_a_backend_written_only_in_shell_passes_conformance(self):
        cfg = config.load(project(mapping(str(SHELL))))
        failed = [f"{n}: {d}" for n, ok, d in board_conformance.run("cli-bridge", cfg) if not ok]
        self.assertEqual(failed, [])

    def test_conformance_runs_from_the_cli_against_the_configured_mapping(self):
        root = project(mapping(str(SHELL)))
        out = subprocess.run(
            [str(support.REPO / ".ravdo" / "ravdo"), "board", "conformance"],
            cwd=root,
            capture_output=True,
            text=True,
            timeout=120,
        )
        self.assertEqual(out.returncode, 0, out.stdout + out.stderr)
        self.assertIn("conformance: all", out.stdout)

    def test_relative_commands_resolve_from_the_project_root(self):
        root = project(mapping("tools/board"))
        (root / "tools").mkdir()
        (root / "tools/board").symlink_to(SHELL)
        failed = [
            n for n, ok, _ in board_conformance.run("cli-bridge", config.load(root)) if not ok
        ]
        self.assertEqual(failed, [])


class PythonExampleTest(unittest.TestCase):
    def test_a_backend_on_the_sdk_passes_conformance_through_the_plugin_protocol(self):
        failed = [f"{n}: {d}" for n, ok, d in board_conformance.run(str(PYTHON)) if not ok]
        self.assertEqual(failed, [])

    @support.slow
    def test_the_one_line_conformance_entry_point(self):
        out = subprocess.run(
            [str(PYTHON), "--conformance"], capture_output=True, text=True, timeout=120
        )
        self.assertEqual(out.returncode, 0, out.stdout + out.stderr)
        self.assertIn("conformance: all", out.stdout)

    @support.slow
    def test_a_python_backend_can_also_be_a_bridge_command(self):
        cfg = config.load(
            project(
                mapping(
                    str(PYTHON),
                    verbs=(
                        "list",
                        "get",
                        "create",
                        "update-status",
                        "validate",
                        "milestones",
                        "records-sync",
                    ),
                )
            )
        )
        failed = [f"{n}: {d}" for n, ok, d in board_conformance.run("cli-bridge", cfg) if not ok]
        self.assertEqual(failed, [])


class BridgeErrorsTest(unittest.TestCase):
    def test_capabilities_lists_only_mapped_verbs(self):
        caps = bridge(mapping("true", verbs=("list", "get"))).call("capabilities")
        self.assertEqual(caps["name"], "cli-bridge")
        self.assertEqual(sorted(caps["verbs"]), ["capabilities", "get", "list"])
        self.assertFalse(caps["passthrough"])

    def test_an_unmapped_verb_says_which_key_to_add(self):
        with self.assertRaises(board_backend.BackendError) as caught:
            bridge(mapping("true", verbs=("list",))).call("get", "AB-1")
        self.assertIn("[board.cli] get", str(caught.exception))

    def test_a_missing_mapping_table_is_explained(self):
        with self.assertRaises(board_backend.BackendError) as caught:
            bridge('[board]\nbackend = "cli-bridge"\n').call("list")
        self.assertIn("[board.cli]", str(caught.exception))

    def test_a_failing_command_reports_its_json_error(self):
        script = project() / "fail"
        script.write_text('#!/bin/sh\necho \'{"error": "no such card"}\'\nexit 1\n')
        script.chmod(0o755)
        with self.assertRaises(board_backend.BackendError) as caught:
            bridge(mapping(str(script), verbs=("get",))).call("get", "AB-1")
        self.assertIn("no such card", str(caught.exception))

    def test_a_failing_command_without_json_reports_its_stderr(self):
        script = project() / "fail"
        script.write_text("#!/bin/sh\necho 'token expired' >&2\nexit 3\n")
        script.chmod(0o755)
        with self.assertRaises(board_backend.BackendError) as caught:
            bridge(mapping(str(script), verbs=("list",))).call("list")
        self.assertRegex(str(caught.exception), r"list.*exit 3.*token expired")

    def test_output_that_is_not_json_is_named(self):
        with self.assertRaises(board_backend.BackendError) as caught:
            bridge(mapping("echo hello", verbs=("list",))).call("list")
        self.assertIn("not JSON", str(caught.exception))

    def test_a_missing_command_is_named(self):
        with self.assertRaises(board_backend.BackendError) as caught:
            bridge(mapping("/no/such/tool", verbs=("list",))).call("list")
        self.assertIn("/no/such/tool", str(caught.exception))

    def test_the_command_gets_the_payload_args_and_protocol_env(self):
        script = project() / "echo-back"
        script.write_text(
            '#!/bin/sh\ncat > "$RAVDO_ROOT/stdin.json"\n'
            'printf \'{"task": {}, "args": "%s", "verb": "%s"}\' "$*" "$RAVDO_BOARD_VERB"\n'
        )
        script.chmod(0o755)
        backend = bridge(mapping(f"{script} --flag", verbs=("create",)))
        out = backend.call("create", "x", payload={"title": "T"})
        self.assertEqual(out, {"task": {}, "args": "--flag create x", "verb": "create"})
        self.assertEqual(json.loads((backend.cfg.root / "stdin.json").read_text()), {"title": "T"})

    def test_passthrough_runs_the_cli_command(self):
        root = project('[board]\nbackend = "cli-bridge"\n[board.cli]\ncli = "echo vendor"\n')
        out = subprocess.run(
            [str(support.REPO / ".ravdo" / "ravdo"), "backlog", "task", "list"],
            cwd=root,
            capture_output=True,
            text=True,
            timeout=60,
            env={k: v for k, v in os.environ.items() if k != "RAVDO_ROOT"},
        )
        self.assertEqual((out.returncode, out.stdout.strip()), (0, "vendor task list"), out.stderr)


if __name__ == "__main__":
    unittest.main()
