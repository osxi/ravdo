---
id: doc-cir-93
title: 'CIR-0093: worker refresh rebases an idle worker''s branch on the base'
type: other
created_date: '2026-11-25'
---

# CIR-0093: worker refresh rebases an idle worker's branch on the base

Status: done 2026-11-25 · Tasks: RV-142, RV-135 · Decisions: none · Commits: 2f056f3, 9e73422

**Scope / outcome.** `ravdo worker refresh <ID>` finds the task's worktree, refuses a working or blocked agent and a dirty worktree, and rebases the branch on the base branch from the main checkout. An up-to-date branch is left alone; a conflict lists the files, aborts the rebase and exits 1 with the branch unchanged.

**Changes** (significant only). framework/lib/ravdo/worker_refresh.py (new), worker.py and cli.py usage, delegation.md (Codex workers), automation-audit.md, tests/test_worker_refresh.py (7 tests, real temp repo and worktree).

**Verification** RED: ImportError. GREEN on test_worker_refresh, test_worker and test_worker_finish (101 tests). Worker `check --jobs 4`: All checks passed (341s). `worker finish`: `check --full` passed. Live: the coordinator ran `worker refresh RV-134` on the real, idle Codex worktree, 3 commits behind main: "rebased feat/rv-134-preset-path-resolve on main: 1 commits on top"; RV-134 then merged with `check --full` green.

**Deviations.** Idle, done and gone agents may be refreshed; only working and blocked refuse. Codex's empty `.aws` placeholder is not dirt, as in `worker watch`.

**Discoveries and limits.** RV-135 live trial, run on the RV-134 Codex worker: told to rebase before its handoff, it did not run the rebase and did not park on an approval prompt; its handoff reported the branch stale (3 behind, 1 ahead) and left the refresh to the coordinator. Not verified: a real conflict.

**Follow-ups** (task ids). None.

## Implementation notes (worker)

Worker: claude sonnet effort medium (batch 2026-11-25, wave 3).

## Integration notes (coordinator)

CDR candidates: none. Corrections: 0. Reachable: yes, `.ravdo/ravdo worker refresh RV-N`, in `ravdo` usage and delegation.md.
