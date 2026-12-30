---
id: RV-430
title: '[EN-026] Run only the checks a broken adapter is meant to fail'
status: Done
assignee:
  - '@rv430'
created_date: '2026-12-29T16:01:18Z'
updated_date: '2026-12-30T05:18:08Z'
field_updated_at:
  status: '2026-12-30T05:18:08.081Z'
  assignee: '2026-12-30T02:25:21.511Z'
  content: '2026-12-30T05:18:08.081Z'
labels:
  - P1
  - size-M
  - lane-core
milestone: m-1
dependencies:
  - RV-427
  - RV-428
priority: high
type: chore
ordinal: 427000
workflow_history:
  - at: '2026-12-29T16:01:18Z'
    status: To Do
  - at: '2026-12-30T02:25:21Z'
    from: To Do
    status: In Progress
  - at: '2026-12-30T05:18:08Z'
    from: In Progress
    status: Done
    checked: {ac: [1, 2, 3, 4, 5, 6], dod: [1, 2, 3, 4, 5]}
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
A test that proves one contract violation is caught runs the checks for it, not the complete conformance suite; complete suites run once per adapter.

## Why
63 tests run conformance suites and use about 224 CPU s. Many assert one or two failures of a broken adapter. `tests/test_workflow_root.py` also repeats complete board, records and telemetry suites (18.6, 7.9 and 3.0 CPU s in the base profile) that other modules run already.

## Evidence
`support.only_check` takes one name, but checks share state (`claim` needs `create`), so it must take several. In a four-job run of six modules on the base and the prototype: notifier 16.8 to 10.1 CPU s, launcher 18.1 to 12.7, flat files 16.1 to 8.8, workflow root 27.0 to 10.0.

`tests/test_run.py` runs all of `test_dispatch` a second time to test the runner (7.3 CPU s in the base profile); a small module made for it is enough.

## Scope
`test_run`, and the launcher, monitor, notifier and flat-files tests with broken adapters, and the repeated suites in `test_workflow_root`, which only need the checks that show the linked workflow is left alone. A name that matches no check fails the test. Every bundled, reference and synthetic adapter keeps its complete suite somewhere, monitors and notifiers included. The check runner tests belong to EN-031.

An assertion that only one check fails now speaks for the selected checks alone; the handoff lists each place where that applies.

## Measurement
The coordinator measures before and after on an idle machine with the report of EN-023; timings taken while other workers run do not count. Judge by process counts and by the CPU of the modules named here, never by a single wall time.

## Decisions
The human, 2026-12-29: accepted that a test with a broken adapter speaks for the selected checks only, as long as every working adapter keeps one complete suite.

## Records
ADR-0006, ADR-0007.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 Each adapter that ran a complete suite in the base still runs one, listed in the handoff with its test
- [x] #2 only_check with a name that no check has fails
- [x] #3 Seeded bugs are listed in the handoff and fail both the old and the new version of the tests: each broken adapter with its violation repaired makes its own test fail
- [x] #4 The launcher, notifier, flat-files and workflow-root modules together use at most 70% of their baseline CPU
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
Launched rv430: provider claude, model opus, effort high.

Coverage: the task's own run and the run on the merged main (15,382 of 16,123 lines, 5,066 of 5,500 branches; baseline 15,334 of 16,075 and 5,063 of 5,496) are lower only at spots that vary between runs without this change: the second-signal branch of install.py and settings.py line 130, whose cause was not found.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Tests with a broken adapter run only the checks it must fail and those these need; only_check takes several names and fails on a name no check has. Every working adapter keeps one complete suite, listed in the handoff. test_run uses one small plugin test in place of all of test_dispatch. One job, idle: launcher, notifier, flat-files and workflow-root went from 59.6 to 35.0 CPU s (59%, goal 70%). All 14 seeded bugs were repeated in scratch copies, old and new. Known limitation: the linked-workflow tests cover the main writes of each store, not every verb. Merged in abe922e; check --full passed (test job 480 s while another worker used the machine, which ravdo does not count); hosted CI passed on Ubuntu, and on macOS with 3706c6a. Only tests changed. No CIR needed.
<!-- SECTION:FINAL_SUMMARY:END -->
