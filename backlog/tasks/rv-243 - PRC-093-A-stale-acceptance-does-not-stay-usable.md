---
id: RV-243
title: '[PRC-093] A stale acceptance does not stay usable'
status: In Progress
assignee:
  - '@rv243'
created_date: '2026-11-29 01:04'
updated_date: '2026-11-29 02:33'
labels:
  - P3
  - size-S
milestone: m-4
dependencies: []
priority: low
type: feature
ordinal: 240000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-228.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 after a section matches its tag again, its old record entry is reported or removed, so the old correction cannot return unnoticed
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
Approved 2026-11-28 (batch 7 of 12, wave 2): claude sonnet medium. After RV-240 (changelog guard).

Launched rv243: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->
