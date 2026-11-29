---
id: RV-246
title: '[INS-023] A terminated init leaves nothing that blocks a retry'
status: In Progress
assignee:
  - '@rv246'
created_date: '2026-11-29 01:10'
updated_date: '2026-11-29 02:15'
labels:
  - P3
  - size-S
milestone: m-4
dependencies: []
priority: low
type: bug
ordinal: 243000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-216.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 an init ended by SIGTERM or SIGHUP after copying the framework leaves no `.ravdo/` or `ravdo.toml` it created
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
Approved 2026-11-28 (batch 7 of 12, wave 1): claude sonnet medium. install.py: RV-247, RV-237, RV-236 run after it.

Launched rv246: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->
