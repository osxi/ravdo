---
id: RV-299
title: >-
  [PRC-132] Check whether worker settings run a quoted `>&` target without a
  prompt
status: Done
assignee:
  - '@rv299'
created_date: '2026-12-16 18:03'
updated_date: '2026-12-20 23:10'
labels:
  - P1
  - size-S
milestone: m-4
dependencies: []
priority: high
type: spike
ordinal: 296000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-292.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 a recorded probe shows, for the shipped Claude settings and Codex rules, whether `git log >&'$''(echo ran)'` runs unprompted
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
Approved by the human 2026-12-20 (interactive) as batch 11, wave 1, settings lane: claude sonnet high. Spike: live-check with claude -p in a detached git worktree of ravdo under ~/.herdr/worktrees/ravdo (no standalone scratch repo; never answer a folder-trust dialog). Findings may reshape RV-288/RV-306.

Launched rv299: provider claude, model sonnet, effort high.

Probe recorded in worker-approvals.md. Claude settings hold the line; Codex rules run it unprompted (follow-up spike PRC-137, P2). Docs-only, no behavior to reach.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Probe recorded (CIR-0213). Claude settings hold a quoted >& target; Codex rules run it unprompted. Follow-ups RV-310 (PRC-137), RV-311 (PRC-138).
<!-- SECTION:FINAL_SUMMARY:END -->
