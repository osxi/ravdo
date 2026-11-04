---
id: RV-89
title: >-
  [PRC-021] Enforce task field conventions: priority from P-label, type,
  Definition of Done at Done
status: In Progress
assignee:
  - '@rv89'
created_date: '2026-10-31 05:01'
updated_date: '2026-11-04 22:10'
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
- [ ] #1 Creating a task with a P-label and no --priority sets the matching priority
- [ ] #2 A board check reports priority/label mismatches and missing type
- [ ] #3 Done warns on unchecked Definition of Done items
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read and CIR linked in Final Summary
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks
<!-- DOD:END -->
