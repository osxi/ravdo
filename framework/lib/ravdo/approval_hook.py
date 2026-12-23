"""Prototype (RV-345), not wired into any launch: a Claude Code hook that judges a worker's Bash
command from the hook's JSON input, where `worker approve` reads it off the worker's pane.

    python3 -I approval_hook.py <project root> <worktree>

`PermissionRequest` runs when a permission dialog is about to show, `PreToolUse` before every call.
For an allow or deny verdict of `[worker.approvals]` it prints that event's decision; an escalation
and every other call print nothing, so Claude Code goes on as without the hook. The policy is the
project root's, never the worktree's copy, which the worker can edit. An error exits 1, which Claude
Code reports and passes over; exit 2 would block the call.
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # run as a script, also under -I

from ravdo import approvals, config

EVENTS = ("PermissionRequest", "PreToolUse")


def decide(cfg: config.Config, worktree: str, data: dict) -> dict | None:
    """The hook's output for one event, or None to leave the call to Claude Code."""
    event = data.get("hook_event_name")
    if event not in EVENTS or data.get("tool_name") != "Bash":
        return None
    command = data["tool_input"]["command"]
    if not isinstance(command, str):
        raise TypeError("tool_input.command is not a string")
    # As `worker approve` judges a prompt, a denied command on any line included. The command is
    # exact here, so the description is not judged, and there is always a plain yes to give.
    prompt = approvals.Prompt("claude", command, options=[approvals.Option(1, "Yes", "1")])
    verdict = approvals.assess(cfg, prompt, worktree)
    if verdict["verdict"] == "escalate":
        return None
    allow = verdict["verdict"] == "allow"
    why = verdict["reason"]
    if not allow:
        why = approvals.GUIDANCE.format(what=f"`{command}`", reason=why, cli=cfg.cli)
    if event == "PreToolUse":
        out = {"permissionDecision": verdict["verdict"], "permissionDecisionReason": why}
    else:
        decision = {"behavior": "allow"} if allow else {"behavior": "deny", "message": why}
        out = {"decision": decision}
    return {"hookSpecificOutput": {"hookEventName": event, **out}}


def main(args: list[str]) -> int:
    try:
        root, worktree = args
        out = decide(config.load(Path(root)), worktree, json.load(sys.stdin))
    except Exception as err:  # whatever went wrong: answer nothing, block nothing
        print(f"ravdo: approval hook: {type(err).__name__}: {err}", file=sys.stderr)
        return 1
    if out:
        print(json.dumps(out))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
