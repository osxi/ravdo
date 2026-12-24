---
id: RV-387
title: '[CORE-104] resume lists the close-out steps still owed'
status: In Progress
assignee:
  - '@rv387'
created_date: '2026-12-24T03:15:24Z'
updated_date: '2026-12-24T03:50:29Z'
field_updated_at:
  content: '2026-12-24T03:50:29.184Z'
  status: '2026-12-24T03:50:29.184Z'
  assignee: '2026-12-24T03:50:29.184Z'
labels:
  - P2
  - size-M
  - lane-core
milestone: m-8
dependencies: []
priority: medium
type: feature
ordinal: 384000
workflow_history:
  - at: '2026-12-24T03:15:24Z'
    status: To Do
  - at: '2026-12-24T03:50:29Z'
    from: To Do
    status: In Progress
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
After a `/clear` or on a new machine, `resume` says which close-out steps are left.

## Why (user value)
Why: user. The vision says state lives in the repository and survives a `/clear` or a new machine. In practice this project's coordinator keeps a notes file by hand under `reports/`, with the owed steps in it; git ignores it and no framework doc names it. `resume` shows none of it. Confirmed on main at c2bddfe on 2026-12-23: with a merged task not yet closed, `resume` listed it as in progress and named no step.

## Scope
Derive owed steps from the board, git, handoffs and telemetry.

## Out of scope
A state file.

## Verification
Failing test first; the relevant full suites; `check --full` at the merge.

## Decisions
None apply.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 resume lists merged tasks that are not Done, launched workers whose task is unclaimed, complete handoffs not yet merged, and handoff follow-ups not filed
- [ ] #2 Each line names the command that settles it, and --json carries the same data
- [ ] #3 With nothing owed it says so, and the output stays within its line limit
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read; Final Summary written (CIR linked if one was needed)
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks only for user impact or the security boundary; other edge cases are Known limitations lines
<!-- DOD:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Batch 16 approved by the human 2026-12-23: provider claude, model opus, effort medium, wave 2.

RV-388 runs beside this slice and owns the test for whether a worker is live (launcher or monitor status). Here, read launch records and worktrees only (worker_state.py); do not add a second liveness helper, and do not edit worker.py.

Launched rv387: provider claude, model opus, effort medium.
<!-- SECTION:NOTES:END -->
