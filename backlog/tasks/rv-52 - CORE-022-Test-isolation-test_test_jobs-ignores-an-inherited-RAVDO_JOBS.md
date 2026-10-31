---
id: RV-52
title: '[CORE-022] Test isolation: test_test_jobs ignores an inherited RAVDO_JOBS'
status: In Progress
assignee:
  - '@rv52'
created_date: '2026-10-31 01:17'
updated_date: '2026-10-31 01:46'
labels:
  - P3
  - size-S
  - lane-core
milestone: m-4
dependencies: []
ordinal: 52000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Found by the RV-34 worker: with RAVDO_JOBS=4 set (as check --jobs 4 does for its test job), test_test_jobs_reaches_the_command_as_ravdo_jobs fails because it expects an empty value. Clear the variable in the test's environment.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 test_test_jobs_reaches_the_command_as_ravdo_jobs passes with RAVDO_JOBS set in the environment, covered by running test --full --jobs 4
<!-- AC:END -->
