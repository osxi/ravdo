---
id: doc-cir-38
title: 'CIR-0038: RV-71 worker close'
type: other
created_date: '2026-11-04'
---

# CIR-0038: RV-71 worker close

Status: done 2026-11-04 · Tasks: RV-71 · Decisions: None · Commits: merge of feat/rv-71-close-out

**Scope / outcome.** `ravdo worker close <ID> [--delete-branch]` runs the close-out after a merge: agent exit, telemetry harvest, worktree removal and workspace close with `--group`. It refuses an unmerged or dirty branch. Branch deletion is opt-in; `worker finish` takes the same flag and no longer deletes the branch by default.

**Changes** (significant only). worker_finish.py (shared `close_out()`, `close()`, `parse_task()`), worker.py dispatch and usage, test_worker_finish.py, integration.md, parity-checklist.md (W-22 done), a note on RV-51.

**Verification** check --full green (43s) after merge and format. Not verified: real Herdr calls (all fake, see RV-113). Worker: claude sonnet medium; it could not run lint, so I ran format after the merge.

**Deviations.** "Merged" means `git merge-base --is-ancestor <branch> HEAD` in the main checkout. The RV-51 audit does not exist yet, so the worker added a note there instead of editing a list.

**Discoveries and limits.** Harvest runs before the worktree is removed, which fixes the lost-attempt-record ordering from RV-96. worker.py conflicted with RV-104 and RV-33 on the usage text; resolved by keeping all three.

**Follow-ups** (task ids). RV-113 now also covers `worker close`.

## Implementation notes (worker)

## Integration notes (coordinator)

Real conflict in worker.py was a union of usage lines.
