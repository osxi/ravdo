---
id: RV-282
title: >-
  [PRC-121] Worker approve does not allow an environment prefix that makes git
  run a program
status: In Progress
assignee:
  - '@rv282'
created_date: '2026-11-29 23:58'
updated_date: '2026-11-30 00:26'
labels:
  - P1
  - size-S
milestone: m-4
dependencies: []
priority: high
type: bug
ordinal: 279000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-260.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 `VISUAL=./x git commit` and `XDG_CONFIG_HOME=cfg git diff` escalate (both are allowed today and ran the program in a scratch repository)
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
Approved by the human 2026-11-29 (interactive) as a 14th slice of batch 8, after RV-276 (approvals.py): claude sonnet high. Escalate rather than hard-deny; no line newly allowed. Cover other variables that can make an allowed command run a program, not only the two in the criterion.

Launched rv282: provider claude, model sonnet, effort high.
<!-- SECTION:NOTES:END -->
