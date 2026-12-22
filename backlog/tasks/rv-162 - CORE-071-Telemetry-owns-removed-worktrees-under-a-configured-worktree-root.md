---
id: RV-162
title: '[CORE-071] Telemetry owns removed worktrees under a configured worktree root'
status: Done
assignee: []
created_date: '2026-11-25 13:59'
updated_date: '2026-12-22 17:06'
labels:
  - P3
  - size-S
  - lane-core
milestone: m-5
dependencies: []
priority: low
type: feature
ordinal: 159000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-157 (CIR-0087): a removed worktree is owned only when a path part equals the checkout's name or it sits beside a live worktree; other layouts are still missed.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 A telemetry.worktree_root_regex setting makes a removed worktree's transcript outside both patterns harvest, and doctor knows the key
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read and CIR linked in Final Summary
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks
<!-- DOD:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Pruned 2026-12-22 in RV-336 (plan approved by the human). Won't do: speculative, no user has asked for it. Reopen with a real use.
<!-- SECTION:FINAL_SUMMARY:END -->
