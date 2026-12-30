---
id: RV-433
title: '[EN-029] Make copying and listing the framework cheaper'
status: In Progress
assignee:
  - '@rv433'
created_date: '2026-12-29T16:01:21Z'
updated_date: '2026-12-30T02:25:45Z'
field_updated_at:
  content: '2026-12-30T02:25:45.254Z'
  status: '2026-12-30T02:25:45.254Z'
  assignee: '2026-12-30T02:25:45.254Z'
labels:
  - P2
  - size-S
  - lane-install
milestone: m-1
dependencies:
  - RV-431
priority: medium
type: chore
ordinal: 430000
workflow_history:
  - at: '2026-12-29T16:01:22Z'
    status: To Do
  - at: '2026-12-30T02:25:45Z'
    from: To Do
    status: In Progress
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
`init`, `upgrade`, `doctor` and the framework switch spend less time on path objects, for users and for tests.

## Evidence
Profiled `ravdo upgrade` runs spend their largest own cost in `Path.relative_to` (78,292 calls), under `copy_framework` and `managed_files`; `doctor` shows the same. In a prototype with string paths the copy went from 85 to 22 ms and the listing from 26 to 9 ms, with the same 196 names. `load_all` went from 147 to 124 ms with `unittest.mock` imported only where the conformance modules use it and one more lazy import that was dropped again, so the share of the first is not known.

## Scope
`copy_framework` in `install.py`, `managed_files` in `lock.py`, the `unittest.mock` imports of the monitor, notifier and telemetry conformance modules. Not in scope: a cache for `worker_state.main_checkout`. It was tried, broke the recorded git calls of `test_shared_main_off` and touches the sandbox boundary.

## Measurement
The coordinator measures before and after on an idle machine with the report of EN-023; timings taken while other workers run do not count. Judge by process counts and by the CPU of the modules named here, never by a single wall time.

## Records
CDR-0053, CDR-0055, CIR-0238.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Copy and listing give the same names, contents and modes as before for the framework, for a skipped agent, for a nested folder and for names with spaces and non-ASCII letters
- [ ] #2 Links and cache folders are treated as before, each with a test
- [ ] #3 Median time of the copy and of the listing is at most half of the baseline over 20 runs
- [ ] #4 Line and branch coverage of framework/ is not below the EN-023 baseline, compared with `test --full --coverage --coverage-base`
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
Launched rv433: provider claude, model opus, effort medium.
<!-- SECTION:NOTES:END -->
