---
id: RV-359
title: '[CORE-092] Board warnings print as a count, with the full list on request'
status: In Progress
assignee:
  - '@rv359'
created_date: '2026-12-23 17:09'
updated_date: '2026-12-23 18:16'
labels:
  - P2
  - size-S
  - lane-core
milestone: m-10
dependencies: []
priority: medium
type: bug
ordinal: 356000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
From the first migration of an existing project to ravdo v0.3.1 (RV-27). About 500 advisory lines buried ready and check.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 ready and check print one line with the number of advisory board warnings and the command that lists them
- [ ] #2 that command prints every warning
- [ ] #3 board problems that fail ready still print in full
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read and CIR linked in Final Summary
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks only for user impact or the security boundary; other edge cases are Known limitations lines
<!-- DOD:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Launched rv359: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->
