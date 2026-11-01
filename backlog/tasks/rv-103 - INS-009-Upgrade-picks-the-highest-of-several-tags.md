---
id: RV-103
title: '[INS-009] Upgrade picks the highest of several tags'
status: To Do
assignee: []
created_date: '2026-11-01 18:19'
labels:
  - P2
  - size-S
  - lane-install
milestone: m-3
dependencies:
  - RV-4
priority: medium
type: bug
ordinal: 101000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
An e2e test proves `ravdo upgrade` with no `--to` picks the highest vX.Y.Z tag when several exist.

## Why (user value)
The default target must be the newest release, not the first or last listed.

## Scope
One e2e test in tests/test_upgrade.py with two tags; fix upgrade.py if it fails.

## Out of scope
Other upgrade behavior.

## Verification
The new test fails first if the choice is wrong, then passes.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 With tags v0.1.1 and v0.1.2 present, upgrade without --to installs v0.1.2
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read and CIR linked in Final Summary
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks
<!-- DOD:END -->
