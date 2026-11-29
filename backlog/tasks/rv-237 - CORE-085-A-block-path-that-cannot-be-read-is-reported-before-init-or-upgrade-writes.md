---
id: RV-237
title: >-
  [CORE-085] A block path that cannot be read is reported before init or upgrade
  writes
status: Done
assignee:
  - '@rv237'
created_date: '2026-11-29 00:24'
updated_date: '2026-11-29 04:50'
labels:
  - P3
  - size-S
milestone: m-4
dependencies: []
priority: low
type: bug
ordinal: 234000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-234.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 with a directory or an unreadable file at AGENTS.md, init and upgrade name it without a traceback and leave the tree unchanged (read in code, not reproduced)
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
Approved 2026-11-28 (batch 7 of 12, wave 3): codex gpt-6.1-sol medium. After RV-247 (init/install).

Launched rv237: provider codex, model gpt-6.1-sol, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
A directory or unreadable file at a block path (AGENTS.md) is named before init, init --self or upgrade writes; the tree is unchanged. CIR-0171. No follow-ups.
<!-- SECTION:FINAL_SUMMARY:END -->
