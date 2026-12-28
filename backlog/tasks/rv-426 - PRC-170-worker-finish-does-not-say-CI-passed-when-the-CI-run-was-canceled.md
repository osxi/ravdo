---
id: RV-426
title: '[PRC-170] worker finish does not say CI passed when the CI run was canceled'
status: In Progress
assignee:
  - '@claude'
created_date: '2026-12-28T16:58:27Z'
updated_date: '2026-12-28T16:59:35Z'
field_updated_at:
  status: '2026-12-28T16:59:35.210Z'
  assignee: '2026-12-28T16:59:35.210Z'
labels:
  - P2
  - size-S
  - lane-process
milestone: m-11
dependencies: []
priority: medium
type: bug
ordinal: 423000
workflow_history:
  - at: '2026-12-28T16:58:27Z'
    status: To Do
  - at: '2026-12-28T16:59:35Z'
    from: To Do
    status: In Progress
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
`worker finish` and `worker commit` say that CI passed only when no run of the commit was canceled.

## Why (user value)
Why: user. On 2026-12-28 finish printed `ok: CI passed` for acec0650a1c2 while its CI run was canceled: the CodeQL run of the same commit had succeeded, and `read_ci` takes one success as enough when nothing failed. The coordinator is told not to look further, so an untested commit can stay on main.

## Scope
`read_ci` in `worker_finish.py`: a canceled run beside a successful one is `canceled`, and the message names that run's URL. Check what integration.md says about it.

## Out of scope
Rerunning a canceled run. Runs that never got a runner (they end as canceled jobs in a failed run).

## Verification
Failing test first, beside `test_canceled_ci_run_is_neither_pass_nor_failure`, with one successful and one canceled run in both orders.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 finish says canceled, not passed, when one workflow of the commit succeeded and another was canceled
- [ ] #2 Runs that are all successful or skipped still read as passed, and a failed run still reads as failed
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read; Final Summary written (CIR linked if one was needed)
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks only for user impact or the security boundary; other edge cases are Known limitations lines
<!-- DOD:END -->
