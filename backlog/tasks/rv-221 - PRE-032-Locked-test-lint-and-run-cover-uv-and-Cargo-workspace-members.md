---
id: RV-221
title: '[PRE-032] Locked test, lint and run cover uv and Cargo workspace members'
status: Done
assignee:
  - '@rv221'
created_date: '2026-11-27 23:06'
updated_date: '2026-12-06 15:12'
labels:
  - P3
  - size-S
milestone: m-3
dependencies: []
priority: low
type: bug
ordinal: 218000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-206.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 in a member whose lockfile is at the workspace root, the preset's test, lint and run leave a stale one byte for byte unchanged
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
Approved by the human 2026-12-05 (interactive) as batch 9, wave 3, presets lane after RV-219: claude sonnet medium. Real uv and Cargo: asdf global rust 1.100.1 resolves from the worktree root.

Launched rv221: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
uv and Cargo workspace members run test, lint and run locked against the root lockfile; real Cargo checked by the coordinator. CIR-0194. No follow-ups.
<!-- SECTION:FINAL_SUMMARY:END -->
