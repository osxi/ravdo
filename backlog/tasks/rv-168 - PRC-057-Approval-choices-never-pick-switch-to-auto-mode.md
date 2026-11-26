---
id: RV-168
title: '[PRC-057] Approval choices never pick switch to auto mode'
status: Done
assignee:
  - '@rv168'
created_date: '2026-11-26 00:39'
updated_date: '2026-11-26 03:50'
labels:
  - P2
  - size-S
  - lane-process
milestone: m-4
dependencies: []
priority: medium
type: bug
ordinal: 165000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-116: the real Claude pane has '3. Yes, and switch to auto mode'; once/always must never choose it.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 on a pane whose only other yes option switches to auto mode, once and always return no option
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
Approved 2026-11-25 (batch of 12, wave 1): claude sonnet medium. One worker runs RV-168, RV-167, RV-169 in order (all edit approvals.py).

Launched rv168: provider claude, model sonnet, effort medium.

2026-11-25 coordinator: merged on feat/rv-168-approval-choices (CHANGELOG conflict with RV-120 resolved by keeping both); check --full green. claude sonnet medium. Reachable: worker approve and worker watch with the bundled Herdr launcher.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
CIR-0105.
<!-- SECTION:FINAL_SUMMARY:END -->
