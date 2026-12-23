---
id: RV-354
title: '[CORE-091] Canceling or timing out a check kills own-session children on macOS'
status: To Do
assignee: []
created_date: '2026-12-23 13:08'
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
- [ ] #1 without `/proc`, a timed-out or canceled job's own-session child is killed
- [ ] #2 the test and `check conformance` detect a live process without `/proc`, and the test starts that child without the `setsid` binary
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read and CIR linked in Final Summary
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks only for user impact or the security boundary; other edge cases are Known limitations lines
<!-- DOD:END -->
