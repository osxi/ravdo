---
id: RV-77
title: '[CORE-043] Stale-lock recovery in the board SDK lock'
status: In Progress
assignee:
  - '@rv77'
created_date: '2026-10-31 04:22'
updated_date: '2026-11-25 02:28'
labels:
  - P3
  - size-S
  - lane-core
milestone: m-9
dependencies: []
priority: low
type: feature
ordinal: 75000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-45.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 a lock dir left by a killed process older than N seconds is reclaimed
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
Launched rv77: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->

## Open questions

- [x] How old must a leftover .board.lock be before it is reclaimed? 60 seconds (human 2026-11-24); keep it a named constant.
