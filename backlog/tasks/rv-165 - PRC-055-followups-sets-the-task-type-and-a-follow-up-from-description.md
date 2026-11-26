---
id: RV-165
title: '[PRC-055] followups sets the task type and a follow-up-from description'
status: Done
assignee:
  - '@rv165'
created_date: '2026-11-25 14:28'
updated_date: '2026-11-26 04:34'
labels:
  - P3
  - size-S
  - lane-process
milestone: m-4
dependencies: []
priority: low
type: feature
ordinal: 162000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-140 (CIR-0091).
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 a filed follow-up carries a configured task type (default feature, or a type: field) and a description naming the handoff's task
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
Approved 2026-11-25 (batch of 12, wave 2): claude sonnet medium, after RV-164 on the same worker.

2026-11-25 coordinator: not on rv164 after all (that worker is haiku; RV-165 was approved for sonnet). Runs on its own sonnet worker after RV-164 merges.

Launched rv165: provider claude, model sonnet, effort medium.

2026-11-25 coordinator: merged, check --full green. claude sonnet medium. Reachable: ravdo followups <handoff>; RV-181 was filed with it. Types are checked against the fixed documented list (custom board types refused, RV-181); multi-task headings name the first id.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
followups sets a type (default feature, or type:) and 'Follow-up from <task>.' CIR-0113; follow-up RV-181.
<!-- SECTION:FINAL_SUMMARY:END -->
