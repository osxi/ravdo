---
id: RV-395
title: '[INS-040] Parallel first runs share the framework cache safely'
status: To Do
assignee: []
created_date: '2026-12-24T15:19:44Z'
labels:
  - P1
  - size-S
  - lane-install
milestone: m-3
dependencies: []
priority: high
type: bug
ordinal: 392000
workflow_history:
  - at: '2026-12-24T15:19:44Z'
    status: To Do
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Why: user. With a pinned framework (v0.5.0, separate workflow repository) several clones or CI jobs that start at once on an empty cache can fail with `[Errno 2]`: one process removes the cache entry that another just made and is reading. The lock is per project, not per cache.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Storing a release never removes a valid cache entry, and still replaces a damaged one
- [ ] #2 A test starts several separate clones at once on one empty cache; it fails on the code before the fix and passes after it
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read; Final Summary written (CIR linked if one was needed)
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks only for user impact or the security boundary; other edge cases are Known limitations lines
<!-- DOD:END -->
