---
id: RV-284
title: '[PRC-123] Worker approve judges git commit hook skipping'
status: Done
assignee:
  - '@rv284'
created_date: '2026-11-29 23:59'
updated_date: '2026-12-16 18:55'
labels:
  - P3
  - size-S
milestone: m-4
dependencies: []
priority: low
type: bug
ordinal: 281000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-260.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 `git commit -n -m x` and `git commit --no-verify -m x` escalate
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
Approved by the human 2026-12-12 (interactive) as batch 10, wave 2, approvals lane: claude sonnet high. Cap differential runs at 4000 lines with a timeout.

Launched rv284: provider claude, model sonnet, effort high.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
worker approve escalates git commit hook skipping (-n, --no-verify); shipped Claude settings ask for the long spellings. CIR-0206, CDR-0021. Follow-up RV-303; -n added to RV-288.
<!-- SECTION:FINAL_SUMMARY:END -->
