---
id: RV-212
title: '[PRC-078] A slice entry cannot silently land in a released changelog section'
status: In Progress
assignee:
  - '@rv212'
created_date: '2026-11-27 04:17'
updated_date: '2026-11-27 23:18'
labels:
  - P3
  - size-S
milestone: m-4
dependencies: []
priority: low
type: feature
ordinal: 209000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-188.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 a test shows that when a release merges before a slice, with a fresh Unreleased heading added above the version or the slice entry at the section end, the entry ends under Unreleased or the check or release procedure fails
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
Approved 2026-11-27 (batch of 12, wave 3): claude sonnet high. After RV-211 (changelog guard).

Launched rv212: provider claude, model sonnet, effort high.
<!-- SECTION:NOTES:END -->
