---
id: RV-274
title: '[INS-030] A half-upgraded tree names its restore command on the next run'
status: In Progress
assignee:
  - '@rv274'
created_date: '2026-11-29 21:36'
updated_date: '2026-12-05 18:47'
labels:
  - P3
  - size-S
milestone: m-4
dependencies: []
priority: low
type: feature
ordinal: 271000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-262.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 after an upgrade stopped with no visible output (closed terminal or SIGKILL), the next upgrade or doctor prints the restore command instead of only asking to commit or stash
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
Approved by the human 2026-12-05 (interactive) as batch 9, wave 2, install lane: claude sonnet medium.

Launched rv274: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->
