---
id: RV-190
title: '[PRE-021] Python and Rust setup keep a committed lockfile unchanged'
status: Done
assignee:
  - '@rv190'
created_date: '2026-11-26 19:27'
updated_date: '2026-11-27 03:53'
labels:
  - P3
  - size-S
milestone: m-3
dependencies: []
priority: low
type: feature
ordinal: 187000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-185.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 with uv.lock or Cargo.lock present, setup fails on a stale lockfile and leaves it unchanged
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
Approved 2026-11-26 (batch of 12, wave 3): claude sonnet medium.

Launched rv190: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
CIR-0132. Python setup runs uv sync --locked and Rust setup cargo fetch --locked when the lockfile exists, so a stale one fails and stays unchanged. Real Cargo not run (RV-209). Follow-ups RV-206..RV-209.
<!-- SECTION:FINAL_SUMMARY:END -->
