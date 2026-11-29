---
id: RV-218
title: '[PRC-079] Worker approve allows the dot-dot-prefixed hidden-file glob'
status: Done
assignee:
  - '@rv218'
created_date: '2026-11-27 23:02'
updated_date: '2026-11-29 01:26'
labels:
  - P3
  - size-S
milestone: m-4
dependencies: []
priority: low
type: feature
ordinal: 215000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-210.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 ls ..?* is allowed while cat ..*/x still escalates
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
Approved 2026-11-28 (batch of 12, wave 3): claude sonnet medium. After RV-231 (approvals.py).

Launched rv218: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
worker approve treats a ..? component start as unable to match dot-dot. CIR-0160. No follow-ups.
<!-- SECTION:FINAL_SUMMARY:END -->
