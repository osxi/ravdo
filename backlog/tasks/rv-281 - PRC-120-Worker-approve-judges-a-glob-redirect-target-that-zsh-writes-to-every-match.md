---
id: RV-281
title: >-
  [PRC-120] Worker approve judges a glob redirect target that zsh writes to
  every match
status: Done
assignee:
  - '@rv281'
created_date: '2026-11-29 22:49'
updated_date: '2026-12-13 23:35'
labels:
  - P2
  - size-S
milestone: m-4
dependencies: []
priority: medium
type: bug
ordinal: 278000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-270.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 `cat notes.txt >*` and `cat notes.txt >^x` are not allowed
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
Approved by the human 2026-12-12 (interactive) as batch 10, wave 1, approvals lane: claude sonnet high. Cap differential runs at 4000 lines with a timeout.

Launched rv281: provider claude, model sonnet, effort high.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Worker approve escalates a glob output redirect target (zsh writes every match). CIR-0200. Follow-up: RV-292 (P0, bash expands a >& target a second time).
<!-- SECTION:FINAL_SUMMARY:END -->
