---
id: RV-348
title: >-
  [PRC-160] A finished Codex worktree with uncommitted changes counts as done,
  awaiting the coordinator's commit
status: Done
assignee:
  - '@rv348'
created_date: '2026-12-22 16:36'
updated_date: '2026-12-23 16:31'
labels:
  - P2
  - size-S
  - lane-process
milestone: m-11
dependencies: []
priority: medium
type: feature
ordinal: 345000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-340.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 `worker watch` reports a Codex worker with a finished handoff and uncommitted changes as done and awaiting commit, not as still working
- [x] #2 `worker finish` on that worktree says to read the diff and commit first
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
Launched rv348: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
CIR-0254
<!-- SECTION:FINAL_SUMMARY:END -->
