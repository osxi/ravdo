---
id: RV-146
title: >-
  [PRC-045] Remind the coordinator to record telemetry for a slice done without
  a worker
status: In Progress
assignee:
  - '@rv146'
created_date: '2026-11-13 01:26'
updated_date: '2026-11-25 14:46'
labels:
  - P3
  - size-S
  - lane-process
milestone: m-4
dependencies: []
priority: low
type: feature
ordinal: 143000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-123: telemetry coordinator <ID> exists but nothing prompts it.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Marking a task Done that has no worker attempt prints the telemetry coordinator command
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
Approved 2026-11-25 (batch of 15, wave 4): claude haiku medium.

Launched rv146: provider claude, model haiku, effort medium.
<!-- SECTION:NOTES:END -->
