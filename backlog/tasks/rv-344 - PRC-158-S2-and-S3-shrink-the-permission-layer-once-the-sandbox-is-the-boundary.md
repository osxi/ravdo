---
id: RV-344
title: >-
  [PRC-158] S2 and S3: shrink the permission layer once the sandbox is the
  boundary
status: To Do
assignee: []
created_date: '2026-12-21 19:23'
labels:
  - P2
  - size-L
  - lane-process
milestone: m-11
dependencies:
  - RV-343
priority: medium
type: feature
ordinal: 341000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
With S1 enforced, shipped settings and worker approve stop trying to be a parser-level boundary.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 S2: shipped settings are short; the 198 ask patterns are gone
- [ ] #2 S3: worker approve escalates anything but a single simple command (about 900 lines out of approvals.py)
- [ ] #3 The criteria of the tasks closed as superseded in RV-336 are must-escalate tests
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
Filed 2026-12-21 from the reviewed go-public plan (human decisions 2026-12-21: accept contributions, keep full history, OS sandbox is the worker boundary, Herdr optional with a headless fallback, long-tail tasks close as won't-fix with a documented limit, S1 lands shortly after the flip).
<!-- SECTION:NOTES:END -->
