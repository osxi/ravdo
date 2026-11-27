---
id: RV-210
title: '[PRC-076] Worker approve allows hidden-file globs that cannot match dot-dot'
status: Done
assignee:
  - '@rv210'
created_date: '2026-11-27 04:06'
updated_date: '2026-11-27 23:02'
labels:
  - P3
  - size-S
milestone: m-4
dependencies: []
priority: low
type: feature
ordinal: 207000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-189.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 ls .[!.]* and ls .??* are allowed while cat .?/x still escalates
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
Approved 2026-11-27 (batch of 12, wave 1): claude sonnet medium. approvals.py: RV-205 runs after it.

Launched rv210: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
CIR-0140 (docs/records/cir/0140-rv-210-worker-approve-allows-hidden-file-globs-that-cannot-match-dot-dot.md). Follow-ups: RV-218 .
<!-- SECTION:FINAL_SUMMARY:END -->
