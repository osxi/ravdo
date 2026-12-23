---
id: RV-364
title: >-
  [CORE-094] Files the worker sandbox holds stay held when the host replaces
  them
status: In Progress
assignee:
  - '@rv364'
created_date: '2026-12-23T18:05:00Z'
updated_date: '2026-12-23T23:33:23Z'
field_updated_at:
  labels: '2026-12-23T23:31:23.203Z'
  content: '2026-12-23T23:33:23.608Z'
  status: '2026-12-23T23:33:23.607Z'
  assignee: '2026-12-23T23:33:23.607Z'
labels:
  - security
  - P2
  - size-M
  - lane-process
milestone: m-11
dependencies: []
priority: medium
type: bug
ordinal: 361000
workflow_history:
  - at: '2026-12-23T23:33:23Z'
    from: To Do
    status: In Progress
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
From RV-343. The sandbox holds a single file only until the host replaces it; the next worker command is held again. Known gap in SECURITY.md and CDR-0035.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 A worker command that is already running cannot write HEAD, index or packed-refs after a commit, branch switch or gc in the main checkout, or worker commands detect that it did
- [ ] #2 It cannot read a credential file that the host replaced, such as ~/.claude.json
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read and CIR linked in Final Summary
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks only for user impact or the security boundary; other edge cases are Known limitations lines
<!-- DOD:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Batch 15, 2026-12-23: CDR-0035 passed over a separate clone per worker as too large a redesign; do not reopen that here. Criterion 1 may be met by detection, criterion 2 may not. If criterion 2 cannot be met inside the scope, say so with evidence in the handoff and leave it open.

Launched rv364: provider claude, model opus, effort high.
<!-- SECTION:NOTES:END -->
