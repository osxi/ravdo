---
id: RV-351
title: '[PRE-051] Python preset test command keeps the time budget contract'
status: In Progress
assignee:
  - '@rv351'
created_date: '2026-12-22 18:07'
updated_date: '2026-12-23 17:11'
labels:
  - P3
milestone: m-1
dependencies: []
priority: low
type: feature
ordinal: 348000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-81.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 in a Python preset project with [check.time_budget] set, check warns on a seeded slow test and skips a listed one without project-written runner code
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read and CIR linked in Final Summary
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks only for user impact or the security boundary; other edge cases are Known limitations lines
<!-- DOD:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Launched rv351: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->
