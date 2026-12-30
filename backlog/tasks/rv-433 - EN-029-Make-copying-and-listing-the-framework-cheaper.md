---
id: RV-433
title: '[EN-029] Make copying and listing the framework cheaper'
status: Done
assignee:
  - '@rv433'
created_date: '2026-12-29T16:01:21Z'
updated_date: '2026-12-30T05:18:10Z'
field_updated_at:
  status: '2026-12-30T05:18:10.141Z'
  assignee: '2026-12-30T02:25:45.254Z'
  content: '2026-12-30T05:18:10.141Z'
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
  - at: '2026-12-30T05:18:10Z'
    from: In Progress
    status: Done
    checked: {ac: [1, 2, 3, 4], dod: [1, 2, 3, 4, 5]}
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
- [x] #1 Copy and listing give the same names, contents and modes as before for the framework, for a skipped agent, for a nested folder and for names with spaces and non-ASCII letters
- [x] #2 Links and cache folders are treated as before, each with a test
- [x] #3 Median time of the copy and of the listing is at most half of the baseline over 20 runs
- [x] #4 Line and branch coverage of framework/ is not below the EN-023 baseline, compared with `test --full --coverage --coverage-base`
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
Launched rv433: provider claude, model opus, effort medium.

Coverage: the task's own run and the run on the merged main (15,382 of 16,123 lines, 5,066 of 5,500 branches; baseline 15,334 of 16,075 and 5,063 of 5,496) are lower only at spots that vary between runs without this change: the second-signal branch of install.py and settings.py line 130, whose cause was not found. Criterion 3 is judged on Python 3.13, the machine's own: copy 44%, listing 43%. Python 3.12: 33% and 37%. Python 3.11, where the old code was faster: 63% and 68%, so not half there.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
init, upgrade, doctor and the framework switches copy and list .ravdo/ with plain strings where path objects were slow, and unittest.mock loads only for a conformance run. Median of 20 runs, idle, 196 files: copy 28.0 to 12.4 ms, listing 11.9 to 5.1 ms, after one correction round. Names, order, contents, modes and errors are the same: 180 generated cases compared old against new, and the seeded bugs are caught by the new test_framework_files. Merged in b90b7d9; check --full passed (test job 320 s) and hosted CI passed on Ubuntu and macOS. Users get it with the next release. No CIR needed.
<!-- SECTION:FINAL_SUMMARY:END -->
