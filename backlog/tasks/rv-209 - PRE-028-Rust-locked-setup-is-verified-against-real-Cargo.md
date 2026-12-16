---
id: RV-209
title: '[PRE-028] Rust locked setup is verified against real Cargo'
status: In Progress
assignee:
  - '@rv209'
created_date: '2026-11-27 03:53'
updated_date: '2026-12-16 18:03'
labels:
  - P3
  - size-S
milestone: m-3
dependencies: []
priority: low
type: chore
ordinal: 206000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-190.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 with real Cargo, rust-tool setup on a stale Cargo.lock exits nonzero and leaves its bytes unchanged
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
Approved by the human 2026-12-12 (interactive) as batch 10, wave 3, presets lane: claude sonnet medium. Real Cargo is installed (asdf rust).

Launched rv209: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->
