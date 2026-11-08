---
id: RV-114
title: '[PRC-026] Pinned ruff available to every worker worktree'
status: To Do
assignee: []
created_date: '2026-11-04 22:28'
updated_date: '2026-11-08 18:08'
labels:
  - P1
  - size-S
  - lane-process
milestone: m-4
dependencies: []
priority: high
ordinal: 112000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Workers repeatedly find ruff missing (No module named ruff) and borrow another worker's /tmp/rv96-tools or ask to install over the network. Found again in RV-33, 97, 98, 104 and 89.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 .ravdo/ravdo format and check work in a fresh worktree with no PYTHONPATH or PATH tricks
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
Folded into RV-119 (coordinator 2026-11-08); close with it.
<!-- SECTION:NOTES:END -->
