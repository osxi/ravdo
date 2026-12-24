---
id: RV-401
title: '[CORE-110] Two coordinators on separate machines can work on one main'
status: To Do
assignee: []
created_date: '2026-12-24T17:43:36Z'
labels:
  - P3
  - size-L
  - lane-core
  - needs-decision
milestone: m-11
dependencies: []
priority: low
type: feature
ordinal: 398000
workflow_history:
  - at: '2026-12-24T17:43:36Z'
    status: To Do
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Why: user. Asked by the human on 2026-12-24. ravdo assumes one coordinator: `worker finish` pushes without fetching first, a claim is a local commit until the next push, and new task, record and roadmap ids can collide. Needs a decision first: whether to build it, or to document rules (a lane per machine, one machine creates tasks and records, pull before each launch and finish, push right after a claim). Outline: finish fetches, merges onto the remote main and redoes the merge when a push is refused; launch pushes the claim before the worker starts; ids are renumbered on a clash or come from a range per machine. Limits stay per machine and shared telemetry is out of scope. Merging stays the bottleneck, since each landing needs a full check.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 The human has decided between building this and documenting the rules
- [ ] #2 Two clones that finish at the same time both land on the remote main, and each landed commit has passed the full check
- [ ] #3 Two clones that claim the same task at the same time end with one owner, and the other is told
- [ ] #4 Tasks and records created in two clones never keep the same id
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read; Final Summary written (CIR linked if one was needed)
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks only for user impact or the security boundary; other edge cases are Known limitations lines
<!-- DOD:END -->
