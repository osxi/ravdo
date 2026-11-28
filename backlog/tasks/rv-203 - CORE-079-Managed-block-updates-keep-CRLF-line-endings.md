---
id: RV-203
title: '[CORE-079] Managed block updates keep CRLF line endings'
status: Done
assignee:
  - '@rv203'
created_date: '2026-11-27 03:26'
updated_date: '2026-11-28 17:58'
labels:
  - P3
  - size-S
milestone: m-4
dependencies: []
priority: low
type: bug
ordinal: 200000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-187 (read in blocks.upsert, not reproduced).
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 refreshing a changed block in a CRLF .gitignore or AGENTS.md leaves every line outside it byte-identical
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
Approved 2026-11-27 (batch of 12, wave 4): claude sonnet medium.

2026-11-28 human: wave 4 runs in the next session (batch approval of 2026-11-27 still holds; the gate is cleared).

Launched rv203: provider claude, model sonnet, effort medium.

Integrated 2026-11-28: check --full green (134s), first pass. Reachable through init and upgrade. CIR-0148. Follow-ups RV-233, RV-234.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
blocks.upsert keeps CRLF: bytes outside a refreshed block are unchanged; the block takes its begin line's ending. CIR-0148. Follow-ups RV-233 (remove keeps CRLF), RV-234 (non-UTF-8 block files).
<!-- SECTION:FINAL_SUMMARY:END -->
