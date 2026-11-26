---
id: RV-177
title: '[PRC-064] A quoted grep pattern with brackets is not denied'
status: In Progress
assignee:
  - '@rv177'
created_date: '2026-11-26 03:49'
updated_date: '2026-11-26 19:19'
labels:
  - P3
  - size-S
milestone: m-4
dependencies: []
priority: low
type: bug
ordinal: 174000
---

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 `grep -E "/home/[^/]+" notes.txt` is not denied while unquoted `grep /etc/*` still is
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
Approved 2026-11-26 (batch of 12, wave 2): claude sonnet medium. Runs after RV-174 (same approvals.py).

Launched rv177: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->
