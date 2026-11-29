---
id: RV-262
title: '[INS-026] An interrupted upgrade leaves the project usable'
status: Done
assignee:
  - '@rv262'
created_date: '2026-11-29 03:44'
updated_date: '2026-11-29 23:51'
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
- [x] #1 an upgrade ended by SIGTERM, SIGHUP or Ctrl-C before its commit leaves the tree as before or prints how to restore it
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
Approved 2026-11-29 (batch 8 of 12, wave 3): claude sonnet medium. After RV-266 (upgrade/install). Print how to restore (as a failed migration does) rather than restoring files automatically.

Launched rv262: provider claude, model sonnet, effort medium.

Human accepted CDR-0013 as built 2026-11-29 (interactive); review-debt cleared.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
An upgrade ended by Ctrl-C, SIGTERM or SIGHUP prints the restore command before its commit, or keeps the commit and names the index repair after it. CIR-0179, CDR-0013 (proposed; review-debt). Follow-ups RV-274, RV-275 (P3).
<!-- SECTION:FINAL_SUMMARY:END -->
