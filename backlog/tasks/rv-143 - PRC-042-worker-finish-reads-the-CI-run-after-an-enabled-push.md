---
id: RV-143
title: '[PRC-042] worker finish reads the CI run after an enabled push'
status: In Progress
assignee:
  - '@rv143'
created_date: '2026-11-12 02:56'
updated_date: '2026-11-25 14:46'
labels:
  - P3
  - size-S
  - lane-process
milestone: m-4
dependencies:
  - RV-51
priority: low
type: feature
ordinal: 140000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
From the RV-51 automation audit (F6), related to RV-80 (the documented post-push CI read).
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 After a push, finish prints the hosted CI result for the pushed commit
- [ ] #2 finish skips the CI wait when the push touches only backlog/ or docs paths (integration.md, RV-80)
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
Approved 2026-11-25 (batch of 15, wave 4): claude sonnet medium.

Launched rv143: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->
