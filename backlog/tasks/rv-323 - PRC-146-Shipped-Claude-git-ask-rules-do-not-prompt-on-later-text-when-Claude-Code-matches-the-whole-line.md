---
id: RV-323
title: >-
  [PRC-146] Shipped Claude git ask rules do not prompt on later text when Claude
  Code matches the whole line
status: To Do
assignee: []
created_date: '2026-12-21 17:00'
labels:
  - P3
  - size-S
  - needs-decision
milestone: m-4
dependencies: []
priority: low
type: feature
ordinal: 320000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-317.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 `git commit -m x; echo ${HOME}; echo -p` runs unprompted in a live worker while `git commit -m x -p` still prompts
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read and CIR linked in Final Summary
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks
<!-- DOD:END -->
