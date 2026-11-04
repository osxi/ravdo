---
id: RV-89
title: >-
  [PRC-021] Enforce task field conventions: priority from P-label, type,
  Definition of Done at Done
status: Done
assignee:
  - '@codex'
created_date: '2026-10-31 05:01'
updated_date: '2026-11-04 22:24'
labels:
  - P2
  - size-S
  - lane-process
milestone: m-4
dependencies: []
priority: medium
type: feature
ordinal: 87000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Convention is in framework/templates/task.md and integration.md step 8. Make the tools honor it: create derives priority from the P-label, a board check warns on a priority that disagrees with its label or a missing type, and marking Done warns while Definition of Done items are unchecked.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 Creating a task with a P-label and no --priority sets the matching priority
- [x] #2 A board check reports priority/label mismatches and missing type
- [x] #3 Done warns on unchecked Definition of Done items
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 check --full is green
- [x] #2 Privacy scan is clean
- [x] #3 Worker handoff read and CIR linked in Final Summary
- [x] #4 Docs updated if behavior changed
- [x] #5 Follow-ups filed as tasks
<!-- DOD:END -->

## Implementation Plan

<!-- SECTION:PLAN:BEGIN -->
Add focused failing tests, derive priority in Backlog.md create paths, report advisory field and Done warnings, update task guidance, and run relevant full suites plus final checks.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Captured RED for all three behaviors (four failing tests); relevant full suites passed after implementation. Warnings are advisory and exclude archived tasks. Final verification recorded in worker handoff.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
CIR-0033. Merged with check --full green.
<!-- SECTION:FINAL_SUMMARY:END -->
