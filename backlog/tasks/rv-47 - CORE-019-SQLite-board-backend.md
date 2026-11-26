---
id: RV-47
title: '[CORE-019] SQLite board backend'
status: In Progress
assignee:
  - '@rv47'
created_date: '2026-10-31 00:47'
updated_date: '2026-11-26 18:35'
labels:
  - P2
  - size-M
  - lane-core
milestone: m-9
dependencies:
  - RV-29
priority: medium
type: feature
ordinal: 47000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
A database-backed board, proving the interface fits a real DB. SQLite ships (stdlib only); the guide shows how to adapt Postgres or others.

## Scope
Bundled `sqlite` backend with schema migration, atomic create via transaction, normalized shape, export to flat files.

## Verification
Conformance suite plus a concurrency test.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Passes the conformance suite including concurrent creates
- [ ] #2 Schema versioned with a migration path
- [ ] #3 Export to the flat-files layout round-trips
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
Approved 2026-11-26 (batch of 12, wave 1): claude opus medium.

Launched rv47: provider claude, model opus, effort medium.
<!-- SECTION:NOTES:END -->
