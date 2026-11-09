---
id: RV-114
title: '[PRC-026] Pinned ruff available to every worker worktree'
status: Done
assignee: []
created_date: '2026-11-04 22:28'
updated_date: '2026-11-09 03:59'
labels:
  - P1
  - size-S
  - lane-process
milestone: m-4
dependencies: []
priority: high
type: chore
ordinal: 112000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Workers repeatedly find ruff missing (No module named ruff) and borrow another worker's /tmp/rv96-tools or ask to install over the network. Found again in RV-33, 97, 98, 104 and 89.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 .ravdo/ravdo format and check work in a fresh worktree with no PYTHONPATH or PATH tricks
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 check --full is green
- [x] #2 Privacy scan is clean
- [x] #3 Worker handoff read and CIR linked in Final Summary
- [x] #4 Docs updated if behavior changed
- [x] #5 Follow-ups filed as tasks
<!-- DOD:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Folded into RV-119 (coordinator 2026-11-08); close with it.

RV-112 reconcile (2026-11-08): closed with RV-119: #1 check --full green (44s, CIR-0041), privacy included; #3 CIR-0041 linked; #4 CONTRIBUTING and README updated; #5 RV-120 filed.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Folded into RV-119: CIR-0041 (docs/records/cir/0041-rv-119-ravdo-setup-and-the-python-guard.md)
<!-- SECTION:FINAL_SUMMARY:END -->
