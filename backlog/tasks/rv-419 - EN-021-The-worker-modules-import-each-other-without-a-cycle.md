---
id: RV-419
title: '[EN-021] The worker modules import each other without a cycle'
status: To Do
assignee: []
created_date: '2026-12-27T01:39:48Z'
labels:
  - P3
  - size-M
  - lane-core
milestone: m-11
dependencies: []
references:
  - framework/lib/ravdo/worker_finish.py
  - framework/lib/ravdo/worker_land.py
  - framework/lib/ravdo/worker_claim.py
priority: low
type: chore
ordinal: 416000
workflow_history:
  - at: '2026-12-27T01:39:48Z'
    status: To Do
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Why: contributor. The human asked for this task on 2026-12-26 after a code quality scan. worker_claim, worker_finish, worker_land, worker_shared_ids and worker_shared_land form one import cycle (pyscn). worker_land and worker_claim import worker_finish for helpers such as git_run, run_cli, step, Stop, find_worker, board_paths and keep_main_task_file, while worker_finish imports both of them. Likely fix: move the shared helpers into a lower module that imports none of the five. Scope: moving code and updating imports and test patches, with no behavior change. Hiding the cycle behind imports inside functions does not count. The separate cycle of board, brief and records is out of scope.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 The five modules have no import cycle, counting imports inside functions
- [ ] #2 A test fails when an import cycle among the worker modules comes back
- [ ] #3 Behavior is unchanged: the worker tests pass with changes only to import and patch targets, apart from the new test
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read; Final Summary written (CIR linked if one was needed)
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks only for user impact or the security boundary; other edge cases are Known limitations lines
<!-- DOD:END -->
