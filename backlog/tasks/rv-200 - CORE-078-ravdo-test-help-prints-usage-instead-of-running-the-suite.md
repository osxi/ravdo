---
id: RV-200
title: '[CORE-078] ravdo test --help prints usage instead of running the suite'
status: In Progress
assignee:
  - '@rv200'
created_date: '2026-11-26 20:53'
updated_date: '2026-11-27 03:33'
labels:
  - P3
  - size-S
  - lane-core
milestone: m-4
dependencies: []
priority: low
type: bug
ordinal: 197000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-173, RV-177 and RV-186: each worker ran test --help and started the whole suite.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 ravdo test --help prints the test usage and exits zero without running any test module
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read and CIR linked in Final Summary
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks
<!-- DOD:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Approved 2026-11-26 (batch of 12, wave 2): codex gpt-6.1-sol medium.

Launched rv200: provider codex, model gpt-6.1-sol, effort medium.
<!-- SECTION:NOTES:END -->
