---
id: RV-157
title: '[CORE-068] Telemetry re-harvest recomputes attempts from removed worktrees'
status: Done
assignee:
  - '@rv157'
created_date: '2026-11-25 04:24'
updated_date: '2026-11-25 13:59'
labels:
  - P2
  - size-S
  - lane-core
milestone: m-5
dependencies: []
priority: medium
type: bug
ordinal: 154000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-30 (CIR-0079): Settings.owns() accepts only a live git worktree, so once worker finish/close removes a worktree its transcripts are never harvested again. harvest --all on 2026-11-24 recomputed 3 sessions; RV-155 and RV-130 kept records with no time split although their transcripts still exist. Own a transcript by its recorded branch (feat/<prefix>-N-*) or the worktree root's path pattern, without storing paths.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 harvest --all recomputes the time split for a synthetic attempt whose worktree was removed but whose transcript remains
- [x] #2 No path is stored in the record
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
Approved 2026-11-25 (batch of 15, wave 1): claude sonnet medium.

Launched rv157: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
CIR-0087 (docs/records/cir/0087-telemetry-re-harvest-owns-removed-worktrees-by-branch-and-path-pattern.md). Follow-up RV-162.
<!-- SECTION:FINAL_SUMMARY:END -->
