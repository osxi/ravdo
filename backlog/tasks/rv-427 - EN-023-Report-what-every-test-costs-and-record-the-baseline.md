---
id: RV-427
title: '[EN-023] Report what every test costs, and record the baseline'
status: Done
assignee:
  - '@rv427'
created_date: '2026-12-29T16:01:15Z'
updated_date: '2026-12-29T20:20:10Z'
field_updated_at:
  status: '2026-12-29T20:20:10.134Z'
  assignee: '2026-12-29T18:27:06.082Z'
  content: '2026-12-29T20:20:10.134Z'
labels:
  - P1
  - size-M
  - lane-core
milestone: m-1
dependencies: []
priority: high
type: chore
ordinal: 424000
workflow_history:
  - at: '2026-12-29T16:01:15Z'
    status: To Do
  - at: '2026-12-29T18:27:06Z'
    from: To Do
    status: In Progress
  - at: '2026-12-29T20:20:10Z'
    from: In Progress
    status: Done
    checked: {ac: [1, 2, 3, 4, 5], dod: [1, 2, 3, 4, 5]}
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
A run of the suite can say what each test costs in wall time and CPU and how many processes the run started, so that later work is judged by numbers that repeat.

## Why
`tests/run.py` prints only per-module failures and one total. The costs below needed a one-off profiler. Baseline of 2026-12-29 at 6edb02e, idle four-core machine, Python 3.12.16, `tests/run.py` with 4 jobs: fast 146.7 s, 503 CPU s, 40,778 processes; full 419.2 s, 1499 CPU s, 102,651 processes. CPU of the same suite varies by about 10% between runs and process counts by under 0.2%.

## Evidence
- The full suite is concentrated: the top 50 of 2357 tests use 32% of the test CPU, the top 200 use 61%.
- `ravdo` commands: 1,099 processes, 505 CPU s. Other Python children: 4,248, 377 CPU s. git: 82,314, 256 CPU s. Fixture gaps: 30 CPU s.
- Four jobs keep the machine about 88% busy and no worker is idle at the end, so scheduling is not the limit today. 11 modules have no entry in `tests/durations.json`.
- One core runs at about 3.1 GHz and four at about 1.4 GHz on the reference machine (power limit), so the same work costs 1.6 to 2 times the CPU seconds under 4 jobs. CPU seconds need a stable companion: the process count.

## Scope
An opt-in report of `tests/run.py`: per test wall and CPU (own and children), time outside tests per module, the total number of processes, slowest first. Reuse the line format of `RAVDO_TEST_TIMES` (CDR-0030) where it fits. The process total comes from the `processes` counter of `/proc/stat`; it counts the whole machine, so it holds only on an idle one, and where the file is missing the report says "not available". With one job the report also gives the processes each test and each module started, as the change of that counter; with more jobs it leaves them out, because modules overlap. Refresh `tests/durations.json`. Record a full coverage baseline for the later tasks.

## Out of scope
Failing a run on a budget (EN-032), any change to a test.

## Records
CDR-0030, CDR-0031, CDR-0032, CIR-0261.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 With the option on, a run lists wall time and CPU for every test it ran and the time spent outside tests for each module; the sum is within 5% of the CPU total the runner prints
- [x] #2 Two full runs on an idle machine report process totals that differ by less than 1%, two one-job runs of a module report the same count per test within 5%, and a system without /proc/stat reports counts as not available instead of failing
- [x] #3 With the option off, the output is unchanged and the CPU of the fast suite is within run-to-run variation
- [x] #4 Every module has an entry in tests/durations.json, and a test fails when one is missing
- [x] #5 The baseline (two fast and two full runs, and line and branch coverage) is in a record that names the machine state and the commands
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
Launched rv427: provider codex, model gpt-6.1-sol, effort medium.

Criterion 2: the human accepted it as met on 2026-12-29 with the exception in CIR-0264 (one of 76 tests in test_worker_finish differed by more than 5% in the first two runs, which fits background activity).
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
The test command takes --costs and reports wall time, own and child CPU for every test, time outside tests per module, and process counts. Every module has a measured entry in tests/durations.json and a test fails when one is missing. Baseline and coverage are in CIR-0264. Written by a Codex worker; review found a crash when a fixture skips every test, fixed with a test. Merged in 156112e; check --full passed on the merge (test job 413 s of 420 s). An earlier full check on the branch failed on time alone (431 s). Hosted CI passed on Ubuntu; the first macOS job got no runner and was rerun. Not verified: a real system without /proc/stat. Contributors reach it from a fresh clone.
<!-- SECTION:FINAL_SUMMARY:END -->
