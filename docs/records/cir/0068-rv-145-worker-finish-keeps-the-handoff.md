---
id: doc-cir-68
title: 'CIR-0068: RV-145 worker finish keeps the handoff'
type: other
created_date: '2026-11-24'
---

# CIR-0068: RV-145 worker finish keeps the handoff

Status: done 2026-11-24 · Tasks: RV-145 · Decisions: none · Commits: 02f93db

**Scope / outcome.** The handoff lives in the worktree's ignored `reports/`, so `worker finish` and `worker close` deleted it along with the worktree before the coordinator had copied the CIR draft and follow-ups. `close_out` now copies `reports/<id>-handoff.md` into the main checkout's `reports/` just before removing the worktree, and prints `ok: kept the handoff at <path>`. A missing handoff prints a note and does not stop the command.

**Changes** (significant only). framework/lib/ravdo/worker_finish.py (`keep_handoff`), tests/test_worker_finish.py (five tests), framework/docs/process/integration.md, framework/CHANGELOG.md.

**Verification** RED: four new tests in test_worker_finish failed first. GREEN: 32 tests OK. Worker `check --jobs 4`: All checks passed. Coordinator `worker finish` ran `check --full`: All checks passed (254s). Not verified: a live Herdr finish with the new code. RV-77 is the first integration to run it.

**Deviations.** An existing handoff of the same name in main's `reports/` is overwritten, since the worktree copy is newer. Only the task's own handoff is copied.

**Discoveries and limits.** This slice was itself integrated by the old finish, so its handoff was copied by hand.

**Follow-ups** (task ids). None.

## Implementation notes (worker)

Worker: claude sonnet effort high (wave 2026-11-24).

## Integration notes (coordinator)

CDR candidates: none. Reachable: yes, on every `worker finish` or `worker close`.
