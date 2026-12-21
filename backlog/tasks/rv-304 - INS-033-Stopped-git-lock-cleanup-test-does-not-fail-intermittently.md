---
id: RV-304
title: '[INS-033] Stopped-git lock cleanup test does not fail intermittently'
status: In Progress
assignee:
  - '@rv304'
created_date: '2026-12-19 22:55'
updated_date: '2026-12-21 01:01'
labels:
  - P3
  - size-S
milestone: m-3
dependencies: []
priority: low
type: bug
ordinal: 301000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-209.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 the cause of the leftover held.lock is identified and the test passes in repeated runs under parallel load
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
Approved by the human 2026-12-20 (interactive) as batch 11, wave 4, Godot/tests lane: claude sonnet medium.

Launched rv304: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->
