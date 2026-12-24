---
id: RV-395
title: '[INS-040] Parallel first runs share the framework cache safely'
status: Done
assignee:
  - '@rv395'
created_date: '2026-12-24T15:19:44Z'
updated_date: '2026-12-24T15:57:08Z'
field_updated_at:
  status: '2026-12-24T15:57:08.613Z'
  assignee: '2026-12-24T15:20:26.972Z'
  content: '2026-12-24T15:57:08.613Z'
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
  - at: '2026-12-24T15:20:26Z'
    from: To Do
    status: In Progress
  - at: '2026-12-24T15:57:08Z'
    from: In Progress
    status: Done
    checked: {ac: [1, 2], dod: [1, 2, 3, 4, 5]}
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Why: user. With a pinned framework (v0.5.0, separate workflow repository) several clones or CI jobs that start at once on an empty cache can fail with `[Errno 2]`: one process removes the cache entry that another just made and is reading. The lock is per project, not per cache.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 Storing a release never removes a valid cache entry, and still replaces a damaged one
- [x] #2 A test starts several separate clones at once on one empty cache; it fails on the code before the fix and passes after it
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 check --full is green
- [x] #2 Privacy scan is clean
- [x] #3 Worker handoff read; Final Summary written (CIR linked if one was needed)
- [x] #4 Docs updated if behavior changed
- [x] #5 Follow-ups filed as tasks only for user impact or the security boundary; other edge cases are Known limitations lines
<!-- DOD:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Launched rv395: provider claude, model opus, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Several clones or CI jobs can start at once on an empty or damaged framework cache. A good entry is never removed or replaced; a damaged one is moved away whole, under a lock on the cache. The process test failed 18 of 20 times on the old code and 0 of 20 on the new. check --full green at the merge. Not verified: Windows and network file systems. A pinned project gets the fix when its pin moves to the next release. No CIR.
<!-- SECTION:FINAL_SUMMARY:END -->
