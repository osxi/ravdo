---
id: RV-406
title: >-
  [CORE-112] The other printed board commands work on the flat-files and sqlite
  boards
status: To Do
assignee: []
created_date: '2026-12-26T01:58:06Z'
updated_date: '2026-12-26T14:42:59Z'
field_updated_at:
  content: '2026-12-26T14:42:59.491Z'
labels:
  - P2
  - size-S
  - lane-core
milestone: m-11
dependencies: []
priority: medium
type: bug
ordinal: 403000
workflow_history:
  - at: '2026-12-26T01:58:06Z'
    status: To Do
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-404.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 on both boards every command that `ravdo resume` prints for an unclaimed or merged task runs without error
- [ ] #2 with a separate workflow repository `worker finish` notes the code commit on the task on both boards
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
Approved by the human on 2026-12-26 for the next session, with a Claude worker, so it can be in v0.7.0.
<!-- SECTION:NOTES:END -->
