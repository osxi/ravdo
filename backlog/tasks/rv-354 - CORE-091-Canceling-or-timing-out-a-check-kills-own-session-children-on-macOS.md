---
id: RV-354
title: '[CORE-091] Canceling or timing out a check kills own-session children on macOS'
status: Done
assignee:
  - '@rv354'
created_date: '2026-12-23 13:08'
updated_date: '2026-12-23 16:47'
labels:
  - P2
milestone: m-11
dependencies: []
priority: medium
type: bug
ordinal: 351000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-339.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 without `/proc`, a timed-out or canceled job's own-session child is killed
- [x] #2 the test and `check conformance` detect a live process without `/proc`, and the test starts that child without the `setsid` binary
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 check --full is green
- [x] #2 Privacy scan is clean
- [x] #3 Worker handoff read and CIR linked in Final Summary
- [x] #4 Docs updated if behavior changed
- [x] #5 Follow-ups filed as tasks only for user impact or the security boundary; other edge cases are Known limitations lines
<!-- DOD:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Launched rv354: provider claude, model sonnet, effort high.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
CIR-0255
<!-- SECTION:FINAL_SUMMARY:END -->
