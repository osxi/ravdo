---
id: RV-257
title: '[PRC-104] An acceptance entry for a file that no longer exists is reported'
status: In Progress
assignee:
  - '@rv257'
created_date: '2026-11-29 03:33'
updated_date: '2026-11-29 21:28'
labels:
  - P3
  - size-S
milestone: m-4
dependencies: []
priority: low
type: feature
ordinal: 254000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-242.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 `check` names a `.ravdo-changelog.json` entry whose file is missing from the project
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
Approved 2026-11-29 (batch 8 of 12, wave 4): claude sonnet medium. After RV-252 (changelog_check.py). A leftover entry fails the check, like a stale one (CIR-0163).

Launched rv257: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->
