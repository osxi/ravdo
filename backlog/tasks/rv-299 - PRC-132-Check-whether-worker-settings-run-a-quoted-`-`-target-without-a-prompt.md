---
id: RV-299
title: >-
  [PRC-132] Check whether worker settings run a quoted `>&` target without a
  prompt
status: To Do
assignee: []
created_date: '2026-12-16 18:03'
labels:
  - P1
  - size-S
milestone: m-4
dependencies: []
priority: high
type: spike
ordinal: 296000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-292.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 a recorded probe shows, for the shipped Claude settings and Codex rules, whether `git log >&'$''(echo ran)'` runs unprompted
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read and CIR linked in Final Summary
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks
<!-- DOD:END -->
