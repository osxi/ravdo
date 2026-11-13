---
id: RV-147
title: '[PRC-046] worker commit verb for post-finish board and records edits'
status: To Do
assignee: []
created_date: '2026-11-13 01:28'
labels:
  - P2
  - size-S
  - lane-process
milestone: m-4
dependencies:
  - RV-138
priority: medium
type: feature
ordinal: 144000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-141: finish commits close-out, but the CIR, criteria and Done edits come afterwards. Reuse worker_finish.commit_board; lands after RV-138 (worker.py).
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 After the coordinator ticks criteria and marks Done, one command commits those board and records edits and leaves the tree clean
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read and CIR linked in Final Summary
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks
<!-- DOD:END -->
