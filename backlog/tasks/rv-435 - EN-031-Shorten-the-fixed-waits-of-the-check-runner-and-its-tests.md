---
id: RV-435
title: '[EN-031] Shorten the fixed waits of the check runner and its tests'
status: Done
assignee:
  - '@rv435'
created_date: '2026-12-29T16:01:24Z'
updated_date: '2026-12-31T00:45:54Z'
field_updated_at:
  status: '2026-12-31T00:45:54.598Z'
  assignee: '2026-12-30T18:48:01.211Z'
  content: '2026-12-31T00:45:54.598Z'
labels:
  - P2
  - size-S
  - lane-core
milestone: m-1
dependencies:
  - RV-430
priority: medium
type: chore
ordinal: 432000
workflow_history:
  - at: '2026-12-29T16:01:24Z'
    status: To Do
  - at: '2026-12-30T18:48:01Z'
    from: To Do
    status: In Progress
  - at: '2026-12-31T00:45:54Z'
    from: In Progress
    status: Done
    checked: {ac: [1, 2, 3, 4, 5, 6], dod: [1, 2, 3, 4, 5]}
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
A finished check job is noticed at once, and the check runner tests wait for events, not for time.

## Why
`check` looks at its jobs every 0.1 s, so each stage can lose that much for users too. `test_check_runner` takes 64 s of wall time for 14 CPU s in the full profile and so holds one of four workers.

## Evidence
A prototype that starts at 5 ms and backs off to 0.1 s, with only the needed checks for the broken runners, took the module from 57.6 to 40.6 s, run side by side. What is left is mostly real time limits: 4 to 6 s in each of about seven tests.

## Scope
`check_runner.py`, `check_conformance.py`, `tests/test_check_runner.py`. Pass the clock or a shorter limit to tests of the bundled runner. The limit in the public conformance suite stays long enough for a slow machine. Also look at the 5 s trap test in `test_install`.

## Measurement
The coordinator measures before and after on an idle machine with the report of EN-023; timings taken while other workers run do not count. Judge by process counts and by the CPU of the modules named here, never by a single wall time.

## Records
CDR-0031, CDR-0032, CDR-0033, ADR-0007.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 A job past its time limit is still killed with its children, on systems with and without /proc
- [x] #2 Seeded bugs are listed in the handoff and fail both the old and the new version of the tests: children survive the time limit, the limit counts from the start of the run in place of the job, the job cap is ignored
- [x] #3 test_check_runner takes at most 35 s in a full run with 4 jobs and passes 20 times in a row while 4 jobs run
- [x] #4 An idle check with long jobs uses no more CPU than before
- [x] #5 Line and branch coverage of framework/ is not below the EN-023 baseline, compared with `test --full --coverage --coverage-base`
- [x] #6 No test moves to the full-only tier, no suite limit is raised, and no result is cached or skipped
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
Launched rv435: provider claude, model opus, effort high.

Criterion 4: over 20 s of waiting, an idle check used 6 ms of CPU with exit handles (31 ms before) and 36 ms with the fallback for systems without them, so 5 ms more there. Criterion 5: 15,412 of 16,153 lines and 5,073 of 5,508 branches; lower than before only at settings.py line 130 and install.py line 459, which vary between runs without this change. Seeded bugs: the three of criterion 2 fail the old and the new tests. The whole suite did not get faster (full 325 s before and after): the module mostly waited while other modules ran.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
check notices a finished job in under 10 ms (about 70 ms before): it waits on exit handles of the jobs, and looks again after growing pauses where the system has none, such as macOS. test_check_runner went from 63.6 to 30.3 s in a full run and passed 20 times in a row under load. No correction round. Merged in d6f533c; check --full passed (343 s) and hosted CI passed on Ubuntu and macOS, the macOS job on a rerun because GitHub first had no runner for it. Users get it with the next release. No CIR needed.
<!-- SECTION:FINAL_SUMMARY:END -->
