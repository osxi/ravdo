---
id: RV-401
title: '[CORE-110] Two coordinators on separate machines can work on one main'
status: To Do
assignee: []
created_date: '2026-12-24T17:43:36Z'
updated_date: '2026-12-26T14:55:57Z'
field_updated_at:
  labels: '2026-12-26T14:42:58.645Z'
  content: '2026-12-26T14:55:57.756Z'
labels:
  - P3
  - size-L
  - lane-core
milestone: m-11
dependencies:
  - RV-409
  - RV-410
  - RV-411
  - RV-412
  - RV-413
  - RV-414
  - RV-415
priority: low
type: feature
ordinal: 398000
workflow_history:
  - at: '2026-12-24T17:43:36Z'
    status: To Do
  - at: '2026-12-26T14:42:58Z'
    checked: {ac: [1]}
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Why: user. ravdo assumes one coordinator: `worker finish` pushes without fetching first, a claim is a local commit until the next push, and new task, record and roadmap ids can collide.

Decided by the human on 2026-12-26: build it, after v0.7.0 (RV-403), behind an opt-in `ravdo.toml` policy key that is off by default. On an id clash the clone that pushes second renumbers its own unpushed ids and the references to them; pushed ids never change. Not yet tried against Backlog.md, which picks its own ids.

First step: split this into slices and show them to the human for approval before any launch.

Outline: finish fetches, merges onto the remote main and redoes the merge when a push is refused; launch pushes the claim before the worker starts. Limits stay per machine and shared telemetry is out of scope. Merging stays the bottleneck, since each landing needs a full check.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 The human has decided between building this and documenting the rules
- [ ] #2 Two clones that finish at the same time both land on the remote main, and each landed commit has passed the full check
- [ ] #3 Two clones that claim the same task at the same time end with one owner, and the other is told
- [ ] #4 Tasks and records created in two clones never keep the same id
- [ ] #5 With the setting off, finish and launch fetch and push exactly as before
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read; Final Summary written (CIR linked if one was needed)
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks only for user impact or the security boundary; other edge cases are Known limitations lines
<!-- DOD:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
2026-12-26: the human dropped the wait for v0.7.0 (RV-403) and approved the split into RV-409, RV-410, RV-411, RV-412, RV-413, RV-414, RV-415. Both layouts; refused on sqlite and without push_after_integrate. This task closes when they are Done.
<!-- SECTION:NOTES:END -->
