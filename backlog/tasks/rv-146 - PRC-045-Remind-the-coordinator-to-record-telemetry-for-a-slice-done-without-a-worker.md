---
id: RV-146
title: >-
  [PRC-045] Remind the coordinator to record telemetry for a slice done without
  a worker
status: Done
assignee:
  - '@rv146'
created_date: '2026-11-13 01:26'
updated_date: '2026-11-25 15:08'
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
- [x] #1 Marking a task Done that has no worker attempt prints the telemetry coordinator command
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 check --full is green
- [x] #2 Privacy scan is clean
- [x] #3 Worker handoff read and CIR linked in Final Summary
- [x] #4 Docs updated if behavior changed
- [x] #5 Follow-ups filed as tasks
<!-- DOD:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Approved 2026-11-25 (batch of 15, wave 4): claude haiku medium.

Launched rv146: provider claude, model haiku, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
CIR-0097 (docs/records/cir/0097-done-edits-remind-the-coordinator-to-record-a-slice-with-no-telemetry-attempt.md).
<!-- SECTION:FINAL_SUMMARY:END -->
