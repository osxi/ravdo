---
id: RV-398
title: '[CORE-109] Record links are made locally, not tracked'
status: In Progress
assignee:
  - '@rv398'
created_date: '2026-12-24T15:19:47Z'
updated_date: '2026-12-24T17:16:38Z'
field_updated_at:
  status: '2026-12-24T17:16:38.464Z'
  assignee: '2026-12-24T17:16:38.464Z'
  content: '2026-12-24T17:16:38.464Z'
labels:
  - P2
  - size-M
  - lane-core
milestone: m-3
dependencies: []
priority: medium
type: feature
ordinal: 395000
workflow_history:
  - at: '2026-12-24T15:19:47Z'
    status: To Do
  - at: '2026-12-24T17:16:38Z'
    from: To Do
    status: In Progress
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Why: user. `backlog/decisions/` and `backlog/docs/` hold one symbolic link per record so that the Backlog.md CLI lists them: 323 of the 1053 board and record files in this repository. `records sync` can rebuild them at any time. Decided by the human on 2026-12-24: git stops tracking them.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Git ignores the record links, and an upgrade takes them out of git in its commit
- [ ] #2 Real files in backlog/decisions/ and backlog/docs/ are left alone and stay tracked
- [ ] #3 A clone without the links passes `records check`; a stale link still fails it
- [ ] #4 `ravdo backlog` and `doctor` create missing links first, and the Backlog.md CLI then lists the decisions
- [ ] #5 This repository no longer tracks its links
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
Launched rv398: provider claude, model opus, effort medium.
<!-- SECTION:NOTES:END -->
