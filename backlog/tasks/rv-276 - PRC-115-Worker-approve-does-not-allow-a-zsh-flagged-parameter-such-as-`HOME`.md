---
id: RV-276
title: >-
  [PRC-115] Worker approve does not allow a zsh flagged parameter such as
  `$=HOME`
status: To Do
assignee: []
created_date: '2026-11-29 21:49'
labels:
  - P1
  - size-S
milestone: m-4
dependencies: []
priority: high
type: bug
ordinal: 273000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-269.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 `cat $=HOME/x`, `cat "$~HOME/x"`, `cat $^HOME/x`, `ls $+HOME` and `git diff --output $=HOME/x` are not allowed
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read and CIR linked in Final Summary
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks
<!-- DOD:END -->
