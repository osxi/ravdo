---
id: RV-164
title: '[PRC-054] Handoff examples use the followups bullet format'
status: Done
assignee:
  - '@rv164'
created_date: '2026-11-25 14:28'
updated_date: '2026-11-26 04:10'
labels:
  - P3
  - size-S
  - lane-process
milestone: m-4
dependencies: []
priority: low
type: chore
ordinal: 161000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-140 (CIR-0091).
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 followups --dry-run accepts the Follow-ups of every handoff example in the framework docs and templates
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
Approved 2026-11-25 (batch of 12, wave 2): claude haiku medium. Same worker then runs RV-165.

Launched rv164: provider claude, model haiku, effort medium.

2026-11-25 coordinator: merged, check --full green. claude haiku medium. Reachable: the handoff template's Follow-ups example now parses with ravdo followups. Proposed PRC-065 (test_brief fixture) not filed: that fixture may test free text on purpose.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Handoff template Follow-ups example is a real followups bullet; test guards it. CIR-0110.
<!-- SECTION:FINAL_SUMMARY:END -->
