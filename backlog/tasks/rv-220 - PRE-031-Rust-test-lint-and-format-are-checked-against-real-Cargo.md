---
id: RV-220
title: '[PRE-031] Rust test, lint and format are checked against real Cargo'
status: Done
assignee:
  - '@rv220'
created_date: '2026-11-27 23:06'
updated_date: '2026-12-06 15:53'
labels:
  - P3
  - size-S
milestone: m-3
dependencies: []
priority: low
type: chore
ordinal: 217000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-206.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 with real Cargo and a stale Cargo.lock, the rust preset's test, lint and format leave it byte for byte unchanged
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
Approved by the human 2026-12-05 (interactive) as batch 9, wave 4, presets lane after RV-221: claude sonnet medium. Real Cargo: asdf global rust 1.100.1.

Launched rv220: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Real-Cargo test: a stale Cargo.lock (crate or workspace root) fails test and lint and stays unchanged; format leaves it unchanged. CIR-0199. No follow-ups.
<!-- SECTION:FINAL_SUMMARY:END -->
