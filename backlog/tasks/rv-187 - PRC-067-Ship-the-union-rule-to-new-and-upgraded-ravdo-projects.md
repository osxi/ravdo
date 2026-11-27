---
id: RV-187
title: '[PRC-067] Ship the union rule to new and upgraded ravdo projects'
status: To Do
assignee: []
created_date: '2026-11-26 18:43'
updated_date: '2026-11-27 02:57'
labels:
  - P3
  - size-S
milestone: m-4
dependencies: []
priority: low
type: feature
ordinal: 184000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-180.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 `ravdo init` writes a `.gitattributes` with `merge=union` for the project's changelog path and `ravdo upgrade` adds it to an existing project without touching other rules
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
Approved 2026-11-26 (batch of 12, wave 1): claude sonnet medium.
<!-- SECTION:NOTES:END -->
