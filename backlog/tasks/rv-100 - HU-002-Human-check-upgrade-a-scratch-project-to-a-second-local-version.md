---
id: RV-100
title: '[HU-002] Human check: upgrade a scratch project to a second local version'
status: To Do
assignee: []
created_date: '2026-11-01 15:56'
labels:
  - P1
  - size-S
  - lane-human
  - needs-decision
milestone: m-2
dependencies:
  - RV-4
priority: high
type: human
ordinal: 98000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Found in the RV-25 scratch run (2026-10-31).

The upgrade step of RV-25 could not run because ravdo upgrade (RV-4) does not exist. After RV-4 lands, install into a scratch project, bump the framework to a second local version and run ravdo upgrade; record what is confusing.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Upgrade run on a scratch project and findings recorded, each triaged into a task or dismissed
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read and CIR linked in Final Summary
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks
<!-- DOD:END -->
