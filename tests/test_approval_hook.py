"""The RV-345 prototype: a Claude Code hook that judges a worker's Bash call from its input."""

import json
import subprocess
import sys
import unittest

import support

HOOK = support.REPO / "framework" / "lib" / "ravdo" / "approval_hook.py"
EVENTS = ("PermissionRequest", "PreToolUse")


def project(approvals: str = ""):
    root = support.mkdtemp()
    text = '[project]\nprefix = "AB"\n' + approvals
    (root / "ravdo.toml").write_text(text, encoding="utf-8")
    return root


class ApprovalHookTest(unittest.TestCase):
    def setUp(self):
        self.root, self.worktree = project(), support.mkdtemp()

    def run_hook(self, given: str, *args: str) -> subprocess.CompletedProcess:
        """As Claude Code runs it: the event on stdin, the worker's worktree as the folder."""
        args = args or (str(self.root), str(self.worktree))
        return subprocess.run(
            [sys.executable, "-I", str(HOOK), *args],
            input=given,
            capture_output=True,
            text=True,
            check=False,
            cwd=self.worktree,
            timeout=30,
        )

    def answer(self, event: str, command: str, tool: str = "Bash") -> dict | None:
        """The hook's decision, or None when it leaves the call to Claude Code."""
        data = {"hook_event_name": event, "tool_name": tool, "tool_input": {"command": command}}
        done = self.run_hook(json.dumps(data))
        self.assertEqual(done.returncode, 0, done.stderr)
        if not done.stdout:
            return None
        out = json.loads(done.stdout)["hookSpecificOutput"]
        self.assertEqual(out["hookEventName"], event)
        return out

    def test_permission_request_allows_an_allowed_command(self):
        out = self.answer("PermissionRequest", "git status")
        self.assertEqual(out["decision"], {"behavior": "allow"})

    def test_permission_request_denies_with_guidance(self):
        decision = self.answer("PermissionRequest", "git push origin main")["decision"]
        self.assertEqual(decision["behavior"], "deny")
        self.assertIn("matches deny rule `git push`", decision["message"])
        self.assertIn("never push", decision["message"])

    def test_pre_tool_use_allows_and_denies(self):
        self.assertEqual(self.answer("PreToolUse", "git status")["permissionDecision"], "allow")
        out = self.answer("PreToolUse", "cat /etc/hosts")
        self.assertEqual(out["permissionDecision"], "deny")
        self.assertIn("outside the worktree", out["permissionDecisionReason"])

    def test_an_escalation_is_left_to_claude_code(self):
        for event in EVENTS:
            for command in ("python3 scripts/regen.py", "git commit --amend", "git status\nls"):
                with self.subTest(event=event, command=command):
                    self.assertIsNone(self.answer(event, command))

    def test_a_denied_command_on_a_later_line_is_denied(self):
        out = self.answer("PermissionRequest", "git status\ngit push")
        self.assertEqual(out["decision"]["behavior"], "deny")

    def test_other_tools_and_events_are_left_alone(self):
        self.assertIsNone(self.answer("PermissionRequest", "git push", tool="Write"))
        self.assertIsNone(self.answer("PostToolUse", "git push"))

    def test_the_policy_is_the_project_roots_not_the_worktrees(self):
        widened = '[worker.approvals]\nallow = ["python3"]\n'
        text = '[project]\nprefix = "AB"\n' + widened
        (self.worktree / "ravdo.toml").write_text(text, encoding="utf-8")
        self.assertIsNone(self.answer("PermissionRequest", "python3 x.py"))
        self.root = project(widened)
        out = self.answer("PermissionRequest", "python3 x.py")
        self.assertEqual(out["decision"], {"behavior": "allow"})

    def test_an_error_answers_nothing_and_never_blocks(self):
        event = {"hook_event_name": "PreToolUse", "tool_name": "Bash", "tool_input": {}}
        good = json.dumps({**event, "tool_input": {"command": "git status"}})
        bad_policy = str(project("[worker.approvals]\nallow = 1\n"))
        cases = {
            "not JSON": ("{", ()),
            "not an object": ("[]", ()),
            "no command": (json.dumps(event), ()),
            "bad policy": (good, (bad_policy, str(self.worktree))),
            "no project": (good, (str(self.worktree), str(self.worktree))),
            "no worktree argument": (good, (str(self.root),)),
        }
        for name, (given, args) in cases.items():
            with self.subTest(name):
                done = self.run_hook(given, *args)
                # exit 2 would block the call; 1 is reported and Claude Code goes on as without us
                self.assertEqual((done.returncode, done.stdout), (1, ""), done.stderr)
                self.assertIn("ravdo: approval hook:", done.stderr)


if __name__ == "__main__":
    unittest.main()
