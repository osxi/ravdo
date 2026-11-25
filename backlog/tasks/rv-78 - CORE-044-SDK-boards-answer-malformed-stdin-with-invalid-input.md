---
id: RV-78
title: '[CORE-044] SDK boards answer malformed stdin with invalid-input'
status: In Progress
assignee:
  - '@rv78'
created_date: '2026-10-31 04:25'
updated_date: '2026-11-25 02:49'
labels:
  - P3
  - size-S
  - lane-core
milestone: m-9
dependencies: []
priority: low
type: bug
ordinal: 76000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-59.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 An SDK board given non-JSON stdin for create exits 1 with {error, code: invalid-input}, and a shared conformance check covers it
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
Launched rv78: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->
