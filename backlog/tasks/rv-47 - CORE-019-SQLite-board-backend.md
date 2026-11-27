---
id: RV-47
title: '[CORE-019] SQLite board backend'
status: Done
assignee:
  - '@rv47'
created_date: '2026-10-31 00:47'
updated_date: '2026-11-27 05:06'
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
- [x] #1 Passes the conformance suite including concurrent creates
- [x] #2 Schema versioned with a migration path
- [x] #3 Export to the flat-files layout round-trips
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
Approved 2026-11-26 (batch of 12, wave 1): claude opus medium.

Launched rv47: provider claude, model opus, effort medium.

2026-11-26 human: CDR-0009 accepted as is (binary DB committed to git; flat-files export is the reviewable form). Review-debt cleared.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
CIR-0116; proposed CDR-0009 (binary DB in git does not merge across worktrees; review-debt). Bundled sqlite backend, conformance 19/19, export/import round-trip. Reachable: ravdo init --board-backend sqlite. No new follow-ups (RV-151 covers close-out paths).
<!-- SECTION:FINAL_SUMMARY:END -->
