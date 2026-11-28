---
id: RV-230
title: '[PRC-085] Worker approve reads a named redirect as bash does'
status: In Progress
assignee:
  - '@rv230'
created_date: '2026-11-28 00:39'
updated_date: '2026-11-28 23:49'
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

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Approved 2026-11-28 (batch of 12, wave 1): claude sonnet high. approvals.py: RV-231, RV-218, RV-232 run after it. Escalate rather than hard-deny.

Launched rv230: provider claude, model sonnet, effort high.
<!-- SECTION:NOTES:END -->
