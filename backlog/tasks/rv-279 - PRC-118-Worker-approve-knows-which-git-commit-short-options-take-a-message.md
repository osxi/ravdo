---
id: RV-279
title: '[PRC-118] Worker approve knows which git commit short options take a message'
status: Done
assignee:
  - '@rv279'
created_date: '2026-11-29 22:17'
updated_date: '2026-12-19 22:56'
labels:
  - P3
  - size-S
milestone: m-4
dependencies: []
priority: low
type: feature
ordinal: 276000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-258.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 `git commit -madd/remove` is allowed while `git commit -F/etc/x` still escalates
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
Approved by the human 2026-12-12 (interactive) as batch 10, wave 3, approvals lane: claude sonnet high. Cap differential runs at 4000 lines with a timeout.

Launched rv279: provider claude, model sonnet, effort high.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
worker approve reads a git commit -m value as message text; -F still escalates. CIR-0209, CDR-0022. Follow-up RV-305.
<!-- SECTION:FINAL_SUMMARY:END -->
