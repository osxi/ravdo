---
id: RV-223
title: '[PRC-081] A project can turn off the changelog guard and keep the union rule'
status: In Progress
assignee:
  - '@rv223'
created_date: '2026-11-27 23:18'
updated_date: '2026-11-28 23:49'
labels:
  - P3
  - size-S
milestone: m-4
dependencies: []
priority: low
type: feature
ordinal: 220000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-211.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 a documented setting removes the check step while .gitattributes keeps merge=union on the changelog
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
2026-11-28 human: yes, add a documented setting that turns the changelog guard off while .gitattributes keeps merge=union on the changelog.

Approved 2026-11-28 (batch of 12, wave 1): claude sonnet medium. Changelog guard: RV-222, RV-224, RV-228 run after it.

Launched rv223: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->
