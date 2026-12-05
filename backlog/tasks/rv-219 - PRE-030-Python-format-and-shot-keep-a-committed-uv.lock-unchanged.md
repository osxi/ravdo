---
id: RV-219
title: '[PRE-030] Python format and shot keep a committed uv.lock unchanged'
status: In Progress
assignee:
  - '@rv219'
created_date: '2026-11-27 23:06'
updated_date: '2026-12-05 18:47'
labels:
  - P3
  - size-S
milestone: m-3
dependencies: []
priority: low
type: bug
ordinal: 216000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-206.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 with a stale uv.lock, the python preset's format and shot leave it byte for byte unchanged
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
Approved by the human 2026-12-05 (interactive) as batch 9, wave 2, presets lane after RV-215: claude sonnet medium.

Launched rv219: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->
