---
id: RV-160
title: '[CORE-070] Refresh derived regressions for earlier merged tasks'
status: In Progress
assignee:
  - '@rv160'
created_date: '2026-11-25 04:54'
updated_date: '2026-11-26 03:53'
labels:
  - P3
  - size-S
  - lane-core
milestone: m-5
dependencies: []
priority: low
type: feature
ordinal: 157000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-82 (CIR-0082): post_merge_fixes and regression update only on a later harvest <ID> or harvest --all; worker finish harvests only its own task, so a fix merged for an older task never updates its record.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 worker finish and close run the derive pass for every stored task, so a fix merged for an older task updates its post_merge_fixes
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
Approved 2026-11-25 (batch of 12, wave 3): claude sonnet medium; starts after RV-166 merges.

Launched rv160: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->
