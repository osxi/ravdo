---
id: RV-208
title: '[PRE-027] Locked setup covers uv and Cargo workspace members'
status: In Progress
assignee:
  - '@rv208'
created_date: '2026-11-27 03:53'
updated_date: '2026-11-27 23:06'
labels:
  - P3
  - size-S
milestone: m-3
dependencies: []
priority: low
type: bug
ordinal: 205000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-190.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 setup in a member whose lockfile is at the workspace root fails on a stale lockfile and leaves it unchanged
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read and CIR linked in Final Summary
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks
<!-- DOD:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Approved 2026-11-27 (batch of 12, wave 3): claude sonnet medium. After RV-206 (python-tool, rust-tool); Cargo via test stubs.

Launched rv208: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->
