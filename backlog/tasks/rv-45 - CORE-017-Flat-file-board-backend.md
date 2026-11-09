---
id: RV-45
title: '[CORE-017] Flat-file board backend'
status: Done
assignee:
  - '@claude'
created_date: '2026-10-31 00:46'
updated_date: '2026-11-09 03:58'
labels:
  - P1
  - size-M
  - lane-core
milestone: m-9
dependencies:
  - RV-29
priority: high
type: feature
ordinal: 45000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
A zero-dependency board backend that stores tasks as plain files on disk.

## Why (user value)
No Node or npx needed; the simplest possible board, and the reference for backend authors.

## Scope
Bundled `flat-files` backend implementing every ADR-0006 verb over a directory of markdown or JSON files, atomic create with a lock, normalized task shape. Selected with [board] backend = "flat-files"; init offers it.

## Verification
Passes the conformance suite including concurrent creates.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 Passes the full board conformance suite
- [x] #2 init can scaffold a project with this backend and check, ready and gates work
- [x] #3 Documented as the minimal reference backend in plugins docs
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Flat-files backend: framework/lib/ravdo/flat_files.py, plugin ravdo-board-flat-files; see reports/rv-45-handoff.md
<!-- SECTION:NOTES:END -->
