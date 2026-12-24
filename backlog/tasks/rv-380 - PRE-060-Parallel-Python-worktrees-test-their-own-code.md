---
id: RV-380
title: '[PRE-060] Parallel Python worktrees test their own code'
status: Done
assignee:
  - '@rv380'
created_date: '2026-12-24T03:15:18Z'
updated_date: '2026-12-24T06:06:49Z'
field_updated_at:
  status: '2026-12-24T06:06:49.674Z'
  assignee: '2026-12-24T05:14:56.428Z'
  content: '2026-12-24T06:06:49.675Z'
labels:
  - P1
  - size-M
  - lane-presets
milestone: m-6
dependencies:
  - RV-379
priority: high
type: bug
ordinal: 377000
workflow_history:
  - at: '2026-12-24T03:15:18Z'
    status: To Do
  - at: '2026-12-24T05:14:56Z'
    from: To Do
    status: In Progress
  - at: '2026-12-24T06:06:49Z'
    from: In Progress
    status: Done
    checked: {ac: [1, 2, 3], dod: [1, 2, 3, 4, 5]}
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
`ravdo test` in each worktree imports that worktree's own `src/`, also when worktrees share a virtual environment.

## Why (user value)
Why: user. Worktrees that share an active virtual environment import each other's code, so a green or red check can describe another branch. This breaks waves, the main use of ravdo. After `setup` in main and then in a worktree, tests in main import the worktree's `src/`; after the worktree is removed, main fails with `ModuleNotFoundError`. Reproduced on main at c2bddfe on 2026-12-23 with a synthetic project. Not verified: two real `worker launch` runs; `setup` was run by hand.

## Scope
`framework/presets/python/dev_deps.py` writes one `.pth` per project name, holding an absolute path, and `worker launch` runs `setup` in every new worktree with the coordinator's environment (`run_setup` in `framework/lib/ravdo/worker_sandbox.py`).

`python-tool` also puts its own checkout's `src/` first, and `setup` in a linked worktree leaves a shared `.pth` alone.

Reproduce: a src-layout project without `uv.lock`, one active virtual environment and a second worktree.

## Out of scope
A virtual environment per worktree made by ravdo.

## Verification
Failing test first; the relevant full suites; `check --full` at the merge.

## Decisions
CDR-0029 chose the `.pth` file and rejected `PYTHONPATH` as the only mechanism. The human approved the amendment above on 2026-12-23; add it there as a dated update line.

## Open questions
- [x] May CDR-0029 be amended as described in Scope? Yes (human, 2026-12-23).
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 With one environment and setup run in main and in two worktrees, ravdo test in each imports its own src/
- [x] #2 Removing a worktree does not break imports in main
- [x] #3 A project with a uv.lock or its own environment per worktree behaves as before
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 check --full is green
- [x] #2 Privacy scan is clean
- [x] #3 Worker handoff read; Final Summary written (CIR linked if one was needed)
- [x] #4 Docs updated if behavior changed
- [x] #5 Follow-ups filed as tasks only for user impact or the security boundary; other edge cases are Known limitations lines
<!-- DOD:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Batch 16 approved by the human 2026-12-23: provider claude, model opus, effort medium, wave 4.

RV-379 landed first in python-tool; build on it. The amendment to CDR-0029 is approved: python-tool puts its own checkout's src/ first, and setup in a linked worktree leaves a shared .pth alone. Synthetic local packages only, no network.

Launched rv380: provider claude, model opus, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Shipped: without uv, test, run and shot in the Python preset put this checkout's own src/ first, and setup in a linked worktree leaves another checkout's link alone. Merge e8ab2ea. Checked: check --full green, Linux CI green; tests use real virtual environments and worktrees. Not verified: two real worker launch runs in a Python project. CDR-0029 has the approved update. Known limitation: worktrees that share an environment still share installed dependencies. No CIR needed. Reachable: a new Python project; an existing one after ravdo upgrade.
<!-- SECTION:FINAL_SUMMARY:END -->
