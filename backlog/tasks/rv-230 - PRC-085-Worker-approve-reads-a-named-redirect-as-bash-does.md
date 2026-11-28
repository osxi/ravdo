---
id: RV-230
title: '[PRC-085] Worker approve reads a named redirect as bash does'
status: To Do
assignee: []
created_date: '2026-11-28 00:39'
labels:
  - P1
  - size-S
milestone: m-4
dependencies: []
priority: high
type: bug
ordinal: 227000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-205.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 `grep -e {v}>o -e /etc/passwd` is denied or escalated
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read and CIR linked in Final Summary
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks
<!-- DOD:END -->
