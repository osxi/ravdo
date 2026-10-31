---
id: RV-47
title: '[CORE-019] SQLite board backend'
status: To Do
assignee: []
created_date: '2026-10-31 00:47'
labels:
  - P2
  - size-M
  - lane-core
milestone: m-9
dependencies:
  - RV-29
ordinal: 47000
priority: medium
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
