---
id: RV-155
title: '[PRC-051] worker exit answers Claude''s background-tasks exit dialog'
status: In Progress
assignee:
  - '@rv155'
created_date: '2026-11-25 03:20'
updated_date: '2026-11-25 03:56'
labels:
  - P2
  - size-S
  - lane-process
milestone: m-4
dependencies: []
priority: medium
type: bug
ordinal: 152000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Found 2026-11-24 (RV-91): /exit opened 'Background work is running' (the worker's own monitor), so exit_agent timed out and finish/close stopped.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 worker finish and close exit a Claude worker that has background monitors running, without manual keys
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read and CIR linked in Final Summary
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks
- [ ] #6 check --full is green
<!-- DOD:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Claimed 2026-11-24: claude sonnet high. One worker also does RV-154 (same launcher code).

Launched rv155: provider claude, model sonnet, effort high.
<!-- SECTION:NOTES:END -->
