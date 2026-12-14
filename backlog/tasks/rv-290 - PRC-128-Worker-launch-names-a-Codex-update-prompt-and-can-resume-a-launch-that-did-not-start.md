---
id: RV-290
title: >-
  [PRC-128] Worker launch names a Codex update prompt and can resume a launch
  that did not start
status: Done
assignee:
  - '@rv290'
created_date: '2026-12-06 15:54'
updated_date: '2026-12-14 00:03'
labels:
  - P2
  - size-S
milestone: m-4
dependencies: []
priority: medium
type: bug
ordinal: 287000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-275. Codex 0.172 opens with a blocking update prompt (to 0.174); worker launch reported it as a possible folder-trust prompt, and resuming the launch needed render_contract, claim and record_codex_start by hand.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 worker launch names a startup update prompt as an update prompt (not folder trust) and still sends no keys
- [x] #2 a documented command sends the rendered contract to a running agent in the retained worktree and claims the task, with no hand-run internals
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
Approved by the human 2026-12-12 (interactive) as batch 10, wave 1, worker lane: claude sonnet medium.

Launched rv290: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
worker launch names a Codex update prompt (no keys, pane kept); new worker resume sends the contract and claims the task. CIR-0202. Follow-ups RV-297, RV-298.
<!-- SECTION:FINAL_SUMMARY:END -->
