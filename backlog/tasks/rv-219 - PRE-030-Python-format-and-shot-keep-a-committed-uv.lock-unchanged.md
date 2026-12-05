---
id: RV-219
title: '[PRE-030] Python format and shot keep a committed uv.lock unchanged'
status: To Do
assignee: []
created_date: '2026-11-27 23:06'
updated_date: '2026-12-05 18:15'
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
<!-- SECTION:NOTES:END -->
