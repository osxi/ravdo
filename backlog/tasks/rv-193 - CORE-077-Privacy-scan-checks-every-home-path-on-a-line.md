---
id: RV-193
title: '[CORE-077] Privacy scan checks every home path on a line'
status: In Progress
assignee:
  - '@rv193'
created_date: '2026-11-26 19:57'
updated_date: '2026-11-27 03:17'
labels:
  - P3
  - size-S
  - lane-core
milestone: m-4
dependencies: []
priority: low
type: bug
ordinal: 190000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-186.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 a line with an allowed placeholder home path followed by another home path is reported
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
Approved 2026-11-26 (batch of 12, wave 2): claude sonnet medium. Runs after RV-192 (same privacy_scan.py).

Launched rv193: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->
