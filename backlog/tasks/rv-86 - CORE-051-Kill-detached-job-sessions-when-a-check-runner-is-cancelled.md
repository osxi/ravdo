---
id: RV-86
title: '[CORE-051] Kill detached job sessions when a check runner is cancelled'
status: In Progress
assignee:
  - '@rv86'
created_date: '2026-10-31 04:52'
updated_date: '2026-11-25 13:59'
labels:
  - P3
  - size-S
  - lane-core
milestone: m-9
dependencies: []
priority: low
type: bug
ordinal: 84000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-62.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Ctrl-C leaves no job running, including jobs that start their own session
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
Approved 2026-11-25 (batch of 15, wave 2): claude sonnet medium.

Launched rv86: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->
