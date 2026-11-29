---
id: RV-262
title: '[INS-026] An interrupted upgrade leaves the project usable'
status: In Progress
assignee:
  - '@rv262'
created_date: '2026-11-29 03:44'
updated_date: '2026-11-29 20:44'
labels:
  - P3
  - size-S
milestone: m-4
dependencies: []
priority: low
type: bug
ordinal: 259000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-246.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 an upgrade ended by SIGTERM, SIGHUP or Ctrl-C before its commit leaves the tree as before or prints how to restore it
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
Approved 2026-11-29 (batch 8 of 12, wave 3): claude sonnet medium. After RV-266 (upgrade/install). Print how to restore (as a failed migration does) rather than restoring files automatically.

Launched rv262: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->
