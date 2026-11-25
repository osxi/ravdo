---
id: RV-142
title: '[PRC-041] Coordinator command to refresh a stale Codex branch'
status: Done
assignee:
  - '@rv142'
created_date: '2026-11-12 02:56'
updated_date: '2026-11-25 14:45'
labels:
  - P3
  - size-S
  - lane-process
milestone: m-4
dependencies:
  - RV-51
priority: low
type: feature
ordinal: 139000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
From the RV-51 automation audit (F5), related to RV-69/RV-135: the Codex sandbox cannot rebase, so the coordinator rebases in the worktree by hand.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 One command rebases an idle worker's worktree on the base branch and reports conflicts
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
Approved 2026-11-25 (batch of 15, wave 3): claude sonnet medium.

Launched rv142: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
CIR-0093 (docs/records/cir/0093-worker-refresh-rebases-an-idle-worker-s-branch-on-the-base.md).
<!-- SECTION:FINAL_SUMMARY:END -->
