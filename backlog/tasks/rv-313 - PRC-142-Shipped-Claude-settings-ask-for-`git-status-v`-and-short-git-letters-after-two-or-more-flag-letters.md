---
id: RV-313
title: >-
  [PRC-142] Shipped Claude settings ask for `git status -v` and short git
  letters after two or more flag letters
status: To Do
assignee: []
created_date: '2026-12-20 23:55'
labels:
  - P3
  - size-S
milestone: m-4
dependencies: []
priority: low
type: feature
ordinal: 310000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-288.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 `git status -v` and `git commit -aie -m x` prompt in a live worker while `git commit -am x` does not
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read and CIR linked in Final Summary
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks
<!-- DOD:END -->
