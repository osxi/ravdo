---
id: RV-233
title: '[CORE-081] Removing a managed block keeps CRLF line endings'
status: Done
assignee:
  - '@rv233'
created_date: '2026-11-28 17:57'
updated_date: '2026-11-29 02:14'
labels:
  - P3
  - size-S
milestone: m-4
dependencies: []
priority: low
type: bug
ordinal: 230000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-203.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 removing the block from a CRLF CLAUDE.md that has its own text leaves every remaining line byte-identical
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
Approved 2026-11-28 (batch of 12, wave 1): codex gpt-6.1-sol medium. blocks.py: RV-234 runs after it.

Launched rv233: provider codex, model gpt-6.1-sol, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
blocks.remove keeps every byte outside the removed block, CRLF included; blank lines around it are no longer trimmed. CIR-0150. No follow-ups.
<!-- SECTION:FINAL_SUMMARY:END -->
