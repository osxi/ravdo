---
id: RV-419
title: '[EN-021] The worker modules import each other without a cycle'
status: Done
assignee:
  - '@rv419'
created_date: '2026-12-27T01:39:48Z'
updated_date: '2026-12-27T18:00:42Z'
field_updated_at:
  status: '2026-12-27T18:00:42.616Z'
  assignee: '2026-12-27T15:57:32.056Z'
  content: '2026-12-27T18:00:42.616Z'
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
  - at: '2026-12-27T15:57:32Z'
    from: To Do
    status: In Progress
  - at: '2026-12-27T18:00:42Z'
    from: In Progress
    status: Done
    checked: {ac: [1, 2, 3], dod: [1, 2, 3, 4, 5]}
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Why: contributor. The human asked for this task on 2026-12-26 after a code quality scan. Counting imports inside functions, nine worker modules form one import cycle: worker, worker_claim, worker_finish, worker_land, worker_refresh, worker_resume, worker_shared_ids, worker_shared_land and worker_slots. worker_land and worker_claim import worker_finish for helpers such as git_run, run_cli, step, Stop, find_worker, board_paths and keep_main_task_file, while worker_finish imports both of them; worker_claim, worker_finish and worker_slots use helpers of worker (fetch_task, git_out, commit_claim, is_codex_worktree, last_line and others), while worker imports them. Likely fix: move the shared helpers into one or more lower modules that import none of the nine. Scope: moving code and updating imports and test patches, with no behavior change. Hiding the cycle behind imports inside functions does not count. Out of scope: the launcher, monitor and notifier conformance modules, and the separate cycle of board, brief and records.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 The nine worker modules named in the description, and any module split out of them, have no import cycle among themselves, counting imports inside functions
- [x] #2 A test fails when an import cycle among the worker modules (every worker*.py) comes back, counting imports inside functions
- [x] #3 Behavior is unchanged: the worker tests pass with changes only to import and patch targets, apart from the new test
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
Approved by the human on 2026-12-27. Scope widened from five to all nine worker modules by the human. Provider codex, model gpt-6.1-sol, effort medium (the human allowed Codex for some slices; the coordinator picked this one). The human sees the diff summary before it is pushed.

Launched rv419: provider codex, model gpt-6.1-sol, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
The shared worker helpers moved to worker_common.py, launch and watch to worker_launch.py, and worker.py only dispatches. The nine worker modules and the two new ones have no import cycle, nested imports included; tests/test_worker_imports.py fails when one comes back. Merged in cff7244 after the human approved the diff summary; check --full passed on the merge (393 s). Of 235 definitions 233 are identical apart from module prefixes, and two lost only the import that made a cycle. Launcher and monitor conformance pass on main. Not verified: a live agent launch with the moved code. No CIR needed. Users can reach it through the same worker commands once it is released.
<!-- SECTION:FINAL_SUMMARY:END -->
