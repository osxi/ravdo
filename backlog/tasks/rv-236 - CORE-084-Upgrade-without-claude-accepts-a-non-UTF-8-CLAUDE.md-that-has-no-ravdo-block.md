---
id: RV-236
title: >-
  [CORE-084] Upgrade without claude accepts a non-UTF-8 CLAUDE.md that has no
  ravdo block
status: Done
assignee:
  - '@rv236'
created_date: '2026-11-29 00:24'
updated_date: '2026-11-29 05:20'
labels:
  - P3
  - size-S
milestone: m-4
dependencies: []
priority: low
type: bug
ordinal: 233000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-234.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 upgrade of a codex-only project whose CLAUDE.md is not UTF-8 and has no ravdo block succeeds and leaves CLAUDE.md byte-identical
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
Approved 2026-11-28 (batch 7 of 12, wave 4): claude sonnet medium. After RV-237 (upgrade).

Launched rv236: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
A codex-only upgrade accepts a non-UTF-8 CLAUDE.md without a ravdo block and leaves it byte-identical. CIR-0172. Follow-ups RV-267 (P2), RV-268.
<!-- SECTION:FINAL_SUMMARY:END -->
