---
id: doc-cir-101
title: 'CIR-0101: Parse the real Claude approval pane'
type: other
created_date: '2026-11-25'
---

# CIR-0101: Parse the real Claude approval pane

Status: done 2026-11-25 · Tasks: RV-116 · Decisions: none · Commits: f44fb60, 540efb1

**Scope / outcome.** A staged live trial gave the first real Claude approval pane. `worker approve` took its `Tip:` line as the command. It now reads the command between the dashed rules, waits for the worker to leave blocked before sending a deny message, and names an unrecognized prompt as such instead of folder trust.

**Changes** (significant only). framework/lib/ravdo/approvals.py; framework/lib/ravdo/launcher_herdr.py; tests/test_approvals.py; tests/fixtures/approval-panes/claude-real-python3.txt (captured, scrubbed and scanned by the coordinator); framework/docs/process/worker-approvals.md; framework/CHANGELOG.md.

**Verification** RED then GREEN against the real fixture and a fake Herdr. Worker `check --jobs 4`: All checks passed (100s). Coordinator `check --full` after merge: All checks passed (101s). Live: `worker approve --once` (key 1) answered two real prompts, one with the new parser from the worktree; `--deny` sent key 4, which refused the command without Enter, but its message failed with `agent_blocked` before the wait fix. Not verified: a live deny with the wait fix, and any Codex pane (RV-170).

**Deviations.** Scope grew mid-slice at the coordinator's request: the wait before the deny message and the ESCALATE wording. A command shown on several lines is never allowed automatically, since a pane cannot tell a wrapped line from a second command.

**Discoveries and limits.** The real Claude layout: a `Tip:` line, the command between `╌` rules, four options including "switch to auto mode", and a bare `No` without an `(esc)` hotkey; a bare digit answers without Enter. Workers start in auto mode from the user's Claude config, so they rarely prompt; the coordinator switched the pane to manual mode with shift+tab. Even in manual mode, simple in-worktree commands (`python3 -c`, `touch`) ran without a prompt while Herdr briefly reported blocked. The first real prompt was most likely answered by the human, whose taps reached the rv116 pane while their SSH client was stuck; telemetry records human_intervention true.

**Follow-ups** (task ids). RV-167, RV-168, RV-169, RV-170.

## Implementation notes (worker)

Worker: claude sonnet effort medium, launched for the trial and given the parser slice after the capture.

## Integration notes (coordinator)

CDR candidates: one (several command lines are never allowed); kept as a safe default in this CIR, no CDR. Corrections: 0. Reachable: yes, `worker approve` with the bundled Herdr launcher, no config change. AC #1 is met for Claude; the Codex half moves to RV-170.
