---
id: doc-cir-135
title: 'CIR-0135: RV-197, RV-198: deny and escalate messages name an unrecognized or trust prompt'
type: other
created_date: '2026-11-26'
---

# CIR-0135: RV-197, RV-198: deny and escalate messages name an unrecognized or trust prompt

Status: done 2026-11-26 · Tasks: RV-197, RV-198 · Decisions: None · Commits: 083a930

**Scope / outcome.** RV-197 and RV-198: the `worker approve --deny` message for a prompt with no
parsed command calls it an unrecognized prompt, and the folder-trust `ESCALATE` line suggests no
flag.

**Changes** (significant only). approvals.py `named()`, `GUIDANCE`, `send()`, `main()`;
worker-approvals.md; CHANGELOG; test_approvals.py.

**Verification** RED (two new tests failed) then GREEN; six related modules passed with `--full`;
fast check `All checks passed. (268s)`. Not verified: a live prompt. Worker: claude sonnet medium.

**Deviations.** The trust line points to the worker's pane. The `BLOCKED` event is unchanged.

**Discoveries and limits.** None.

**Follow-ups** (task ids). None.

## Implementation notes (worker)
Reachable from a fresh start: `worker approve` prints and sends the new wording.

## Integration notes (coordinator)
RV-197 and RV-198 ran bundled on one branch (human). CDR candidates: none. Merged by hand (the human's uncommitted Groma edits); check --full green (299s).
