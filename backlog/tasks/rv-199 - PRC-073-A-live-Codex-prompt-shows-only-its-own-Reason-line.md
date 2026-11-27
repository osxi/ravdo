---
id: RV-199
title: '[PRC-073] A live Codex prompt shows only its own Reason line'
status: Done
assignee:
  - '@rv199'
created_date: '2026-11-26 20:47'
updated_date: '2026-11-27 04:32'
labels:
  - P3
  - size-S
milestone: m-4
dependencies: []
priority: low
type: bug
ordinal: 196000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-176.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 a pane with an older Codex block above a live one parses with the live prompt's Reason line, or none when it has none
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
Approved 2026-11-26 (batch of 12, wave 4): claude sonnet medium. Runs after RV-197/198 (same approvals.py).

Launched rv199: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
CIR-0136. The Codex Reason line is searched upward from the live $ line and stops at an older block's command, options or question, so a pane with an older block shows only the live reason or none. Synthetic panes; RV-170 for real ones. No follow-ups.
<!-- SECTION:FINAL_SUMMARY:END -->
