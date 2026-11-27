---
id: RV-197
title: '[PRC-071] The deny message for a prompt with no command names it'
status: Done
assignee:
  - '@rv197'
created_date: '2026-11-26 20:38'
updated_date: '2026-11-27 04:23'
labels:
  - P3
  - size-S
milestone: m-4
dependencies: []
priority: low
type: bug
ordinal: 194000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-175.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 `worker approve --deny` on a prompt with no parsed command sends a message that calls it an unrecognized prompt and has no empty backticks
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
Approved 2026-11-26 (batch of 12, wave 3): claude sonnet medium, bundled with RV-198 on one branch (human). Runs after RV-189 (same approvals.py).

Launched rv197: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
CIR-0135 (RV-197 and RV-198 bundled). A deny on a prompt with no command calls it an unrecognized prompt (no empty backticks); a folder-trust ESCALATE line points to the worker's pane and suggests no flag. No follow-ups.
<!-- SECTION:FINAL_SUMMARY:END -->
