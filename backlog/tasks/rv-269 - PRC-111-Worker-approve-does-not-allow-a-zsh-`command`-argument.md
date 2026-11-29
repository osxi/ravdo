---
id: RV-269
title: '[PRC-111] Worker approve does not allow a zsh `=command` argument'
status: To Do
assignee: []
created_date: '2026-11-29 05:27'
labels:
  - P1
  - size-S
milestone: m-4
dependencies: []
priority: high
type: bug
ordinal: 266000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-249.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 `git diff --output =ls` is not allowed, or workers are shown not to run zsh
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read and CIR linked in Final Summary
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks
<!-- DOD:END -->
