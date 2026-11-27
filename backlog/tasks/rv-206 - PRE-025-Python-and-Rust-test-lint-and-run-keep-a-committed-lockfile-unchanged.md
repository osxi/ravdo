---
id: RV-206
title: >-
  [PRE-025] Python and Rust test, lint and run keep a committed lockfile
  unchanged
status: In Progress
assignee:
  - '@rv206'
created_date: '2026-11-27 03:53'
updated_date: '2026-11-27 22:43'
labels:
  - P3
  - size-S
milestone: m-3
dependencies: []
priority: low
type: bug
ordinal: 203000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-190.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 with a stale uv.lock or Cargo.lock, the preset's test, lint and run commands leave it byte for byte unchanged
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
Approved 2026-11-27 (batch of 12, wave 2): claude sonnet medium. After RV-207 (python-tool); Cargo via test stubs.

Launched rv206: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->
