---
id: doc-cir-77
title: 'CIR-0077: Worker exit answers the background-work dialog; launch confirms submission'
type: other
created_date: '2026-11-24'
---

# CIR-0077: Worker exit answers the background-work dialog; launch confirms submission

Status: done 2026-11-24 · Tasks: RV-155, RV-154 · Decisions: none · Commits: 7f8c339, 2c9a779

**Scope / outcome.** `worker finish` and `close` stopped when Claude's `/exit` opened "Background work is running" (RV-91), and a launch once left the contract unsent in the input box (RV-132). Close-out now presses Enter once when that dialog is visible with the cursor on "Exit and stop tasks". After sending the contract, launch waits for the agent to leave idle, presses Enter once if it hasn't, and otherwise fails with `agent_not_ready`, leaving the pane open.

**Changes** (significant only). framework/lib/ravdo/worker_finish.py (dialog answer), framework/lib/ravdo/launcher_herdr.py (submit confirmation), framework/lib/ravdo/launcher_conformance.py (the fake Herdr answers `agent wait`), tests/test_worker.py, tests/test_worker_finish.py, delegation.md, worker/README.md, CHANGELOG.

**Verification** Tests written first and seen failing, then passing, against a fake Herdr. Worker `check --jobs 4`: All checks passed (283s). Coordinator `worker finish`: `check --full` All checks passed (236s); rv155 exited cleanly. Coordinator checked against the real Herdr: `agent send-keys <agent> enter` is accepted and an unknown key is rejected; `agent wait --timeout` exits 1 on timeout. Not verified: Enter on the live dialog exits the agent (rv155 had no monitor running at exit), and the launch re-send on a really slow agent.

**Deviations.** Chose "Exit and stop tasks" over "Move to background and exit", because the worktree is removed right after. A blocked agent counts as having left idle and is never sent a key. One wait is 10s, under `herdr()`'s 15s call limit.

**Discoveries and limits.** `telemetry outcome accepted` takes true/false, while integration.md lists first_pass/after_rework/rejected (that's RV-144). The coordinator shell had no `npx` on its PATH, yet `doctor` reported clean.

**Follow-ups** (task ids). RV-156 (live trial).

## Implementation notes (worker)

Worker: claude sonnet effort high (wave 2026-11-24). One worker did both tasks on feat/rv-155-exit-dialog.

## Integration notes (coordinator)

CDR candidates: none. Corrections: 0. Reachable: yes, through the normal `worker launch|finish|close` path.
