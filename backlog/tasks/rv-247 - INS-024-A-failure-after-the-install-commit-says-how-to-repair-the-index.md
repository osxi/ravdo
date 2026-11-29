---
id: RV-247
title: '[INS-024] A failure after the install commit says how to repair the index'
status: In Progress
assignee:
  - '@rv247'
created_date: '2026-11-29 01:10'
updated_date: '2026-11-29 03:45'
labels:
  - P3
  - size-S
milestone: m-4
dependencies: []
priority: low
type: bug
ordinal: 244000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-216.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 when updating the index after the install commit fails, git status shows no staged deletion of the install's paths, or init names the command that fixes it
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
Approved 2026-11-28 (batch 7 of 12, wave 2): claude sonnet medium. After RV-246 (install.py).

Launched rv247: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->
