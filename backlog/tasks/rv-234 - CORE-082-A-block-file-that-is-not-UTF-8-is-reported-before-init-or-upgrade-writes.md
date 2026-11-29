---
id: RV-234
title: >-
  [CORE-082] A block file that is not UTF-8 is reported before init or upgrade
  writes
status: Done
assignee:
  - '@rv234'
created_date: '2026-11-28 17:57'
updated_date: '2026-11-29 02:14'
labels:
  - P3
  - size-S
milestone: m-4
dependencies: []
priority: low
type: bug
ordinal: 231000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-203 (read in code, not reproduced).
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 with a non-UTF-8 AGENTS.md, CLAUDE.md or .gitignore, init and upgrade name the file without a traceback and leave the tree unchanged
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
Approved 2026-11-28 (batch of 12, wave 2): claude sonnet medium. After RV-233 (blocks.py); RV-216 (init) runs after it.

Launched rv234: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
init, init --self and upgrade name a non-UTF-8 block file and write nothing. CIR-0153. Follow-ups RV-236, RV-237.
<!-- SECTION:FINAL_SUMMARY:END -->
