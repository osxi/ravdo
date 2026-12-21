---
id: RV-328
title: >-
  [PRC-151] Shipped Claude settings hold `add` and `status` risky letters after
  three or more flag letters
status: To Do
assignee: []
created_date: '2026-12-21 17:43'
labels:
  - P3
  - size-S
milestone: m-4
dependencies: []
priority: low
type: feature
ordinal: 325000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-313.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 `git add -nvAf x` and `git status -sbzv` prompt in a live worker while `git add -nv x` and `git status -sb` do not
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read and CIR linked in Final Summary
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks
<!-- DOD:END -->
