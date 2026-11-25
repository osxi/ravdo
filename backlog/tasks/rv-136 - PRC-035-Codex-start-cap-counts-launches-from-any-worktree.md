---
id: RV-136
title: '[PRC-035] Codex start cap counts launches from any worktree'
status: Done
assignee:
  - '@rv136'
created_date: '2026-11-12 02:43'
updated_date: '2026-11-25 15:28'
labels:
  - P3
  - size-S
  - lane-process
milestone: m-4
dependencies:
  - RV-70
priority: low
type: feature
ordinal: 133000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-70: starts are recorded under the checkout launch runs in, so a launch from a linked worktree counts separately.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 Launching Codex from a linked worktree counts the same starts as launching from the main checkout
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
Approved 2026-11-25 (batch of 15, wave 5): claude sonnet medium.

Launched rv136: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
CIR-0099 (docs/records/cir/0099-the-codex-start-cap-counts-launches-from-any-worktree.md).
<!-- SECTION:FINAL_SUMMARY:END -->
