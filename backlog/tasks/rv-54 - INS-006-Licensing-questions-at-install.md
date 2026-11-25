---
id: RV-54
title: '[INS-006] Licensing questions at install'
status: Done
assignee:
  - '@rv54'
created_date: '2026-10-31 01:24'
updated_date: '2026-11-25 04:49'
labels:
  - P2
  - size-S
  - lane-install
milestone: m-3
dependencies: []
priority: medium
type: feature
ordinal: 54000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
From RV-38: init should offer the licensing setup.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 init writes a [licensing] block and a starter CREDITS.md from the answers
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
Claimed 2026-11-24: claude sonnet medium.

Launched rv54: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
CIR-0081 (docs/records/cir/0081-install-asks-the-licensing-questions-and-writes-credits-md.md).
<!-- SECTION:FINAL_SUMMARY:END -->
