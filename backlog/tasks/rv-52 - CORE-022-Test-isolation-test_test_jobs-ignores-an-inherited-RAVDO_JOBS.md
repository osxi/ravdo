---
id: RV-52
title: '[CORE-022] Test isolation: test_test_jobs ignores an inherited RAVDO_JOBS'
status: Done
assignee:
  - '@rv52'
created_date: '2026-10-31 01:17'
updated_date: '2026-11-09 03:58'
labels:
  - P3
  - size-S
  - lane-core
milestone: m-4
dependencies: []
priority: low
type: bug
ordinal: 52000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Found by the RV-34 worker: with RAVDO_JOBS=4 set (as check --jobs 4 does for its test job), test_test_jobs_reaches_the_command_as_ravdo_jobs fails because it expects an empty value. Clear the variable in the test's environment.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 test_test_jobs_reaches_the_command_as_ravdo_jobs passes with RAVDO_JOBS set in the environment, covered by running test --full --jobs 4
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Captured RED with test --full --jobs 4 -k test_test_jobs_reaches_the_command_as_ravdo_jobs (inherited value 4 instead of empty). Scoped environment patch clears RAVDO_JOBS for this test and restores the environment afterward. GREEN: test --full --jobs 4 ran 149 tests, OK. Production behavior unchanged; worker handoff is in reports/rv-52-handoff.md.
<!-- SECTION:NOTES:END -->
