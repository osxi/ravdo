---
id: doc-cir-32
title: 'CIR-0032: RV-33 worker finish'
type: other
created_date: '2026-11-04'
---

# CIR-0032: RV-33 worker finish

Status: done 2026-11-04 · Tasks: RV-33 · Decisions: None · Commits: merge of feat/rv-33-worker-finish

**Scope / outcome.** `ravdo worker finish <ID>` scripts the mechanical integration steps: merge --no-ff, unmerged check, format, check --full, outcome, agent exit, harvest, worktree and branch removal, workspace close, and push only when `policy.push_after_integrate` is true. It stops at the first failure.

**Changes** (significant only). worker_finish.py (new), worker.py and cli.py dispatch, integration.md and delegation.md, test_worker_finish.py with a fake herdr.

**Verification** check --full green (46s) after merge. Not verified: real Herdr calls, real push, real subprocesses (all faked). Worker: claude sonnet medium.

**Deviations.** A workspace with no matching `worktree.path` is skipped with a note. Branch deletion is `git branch -d` only; RV-71 adds the opt-in flag. `agent exit` is not awaited before harvest.

**Discoveries and limits.** Herdr command shapes are assumed from the fake. The worker used another worker's pinned ruff via PYTHONPATH, the same missing-ruff friction as before.

**Follow-ups** (task ids). RV-71, RV-113.

## Implementation notes (worker)

## Integration notes (coordinator)

Task-file merge conflict resolved by keeping the worker frontmatter.
