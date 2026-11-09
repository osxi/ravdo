---
id: RV-32
title: '[CORE-011] check --jobs and a configured format step'
status: Done
assignee:
  - '@worker'
created_date: '2026-10-30 21:14'
updated_date: '2026-11-09 03:58'
labels:
  - P1
  - size-S
  - lane-core
milestone: m-1
dependencies:
  - RV-1
priority: high
type: feature
ordinal: 32000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Workers run format then a fast check with limited jobs because several workers share one machine; the coordinator runs the full check with default jobs. ravdo check has no --jobs and ravdo.toml has no format command, yet AGENTS.md tells workers to run format. Add --jobs N to check and test, wire a format command (Python formatting arrives with the ruff task), and make AGENTS.md and the contract match what exists.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 ravdo check --jobs N limits parallel jobs and is covered by a test
- [x] #2 ravdo format runs a configured command, and ravdo.toml configures one for ravdo itself
- [x] #3 AGENTS.md and the worker contract only mention commands that exist
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Claimed by coordinator 2026-10-30. Provider claude, model sonnet (standard tier), effort medium.
<!-- SECTION:NOTES:END -->
