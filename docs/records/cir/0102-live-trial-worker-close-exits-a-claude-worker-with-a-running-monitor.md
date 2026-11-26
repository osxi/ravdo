---
id: doc-cir-102
title: 'CIR-0102: Live trial: worker close exits a Claude worker with a running monitor'
type: other
created_date: '2026-11-25'
---

# CIR-0102: Live trial: worker close exits a Claude worker with a running monitor

Status: done 2026-11-25 · Tasks: RV-156 · Decisions: none · Commits: none (trial only)

**Scope / outcome.** A staged trial for the RV-155 exit dialog and the RV-154 launch re-send, both earlier tested only against a fake Herdr. A Claude worker left a Monitor (`sleep 3600`) and a background shell running; `worker close RV-156` exited it with no manual keys in 3s, removed the worktree and closed the workspace, and no `sleep 3600` process was left behind.

**Changes** (significant only). None.

**Verification** Live, real Herdr and Claude: `worker close` printed `ok: exit agent rv156` and the steps after it. Launches: all 17 Claude and Codex launches on 2026-11-25 submitted without `agent_not_ready`; the RV-116 trial's follow-up prompts sat unsent once and needed one Enter, the case `confirm_submitted` handles. Not verified: a launch known to be slow reporting `agent_not_ready`.

**Deviations.** The worker added a background shell beside the Monitor, since the Monitor expires after 30 minutes.

**Discoveries and limits.** A Claude worker runs in auto mode by default, so the trial's `python3` command ran without a prompt.

**Follow-ups** (task ids). None.

## Implementation notes (worker)

Worker: claude sonnet effort medium; no commits.

## Integration notes (coordinator)

CDR candidates: none. Corrections: 0. Reachable: yes, `worker close <ID>`.
