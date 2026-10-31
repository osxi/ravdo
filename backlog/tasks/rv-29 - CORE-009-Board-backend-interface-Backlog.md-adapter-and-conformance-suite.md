---
id: RV-29
title: '[CORE-009] Board backend interface, Backlog.md adapter and conformance suite'
status: In Progress
assignee:
  - '@rv29'
created_date: '2026-10-30 03:47'
updated_date: '2026-10-31 01:21'
labels:
  - P0
  - size-L
  - lane-core
milestone: m-3
dependencies:
  - RV-28
priority: high
ordinal: 29000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
Put the board behind a backend interface; the Backlog.md code becomes the bundled default backend (ADR-0006).

## Why (user value)
Backlog.md works out of the box, and another tracker is a plugin plus a passing conformance suite, not a fork.

## Scope
Verbs (JSON, one subprocess per call): capabilities, list, get, create, update-status, validate, milestones, records-sync. Normalized task shape: id, title, status, lane, labels, milestone, dependencies, priority, size, acceptance criteria, body. Core keeps ready list, gates, duplicate roadmap id, milestone and criteria checks, computed on the normalized shape. Move into the bundled backlog-md backend: frontmatter parsing (board.load), the create lock and id reservation (backlog_create), npx and the pinned version, record symlinks (records.link/sync), and the backlog config and milestone scaffold from init. [board] backend = "backlog-md" by default; other names resolve to ravdo-board-<name> or a path. The ravdo backlog passthrough is served by the backend. Conformance suite any backend runs; a tiny in-memory reference backend proves the interface is not Backlog.md shaped.

## Out of scope
Writing a second real tracker backend; changing where records live (docs/records stays).

## Verification
Existing board, records and create tests pass unchanged against the backlog-md backend. The conformance suite passes for backlog-md and the reference backend. Switching [board] backend to the reference backend changes ready output with no core edits.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 ready, gates and board checks run on the normalized task shape only
- [ ] #2 All Backlog.md specific code lives in the bundled backlog-md backend
- [ ] #3 [board] backend selects a backend by name or path; the default needs no configuration
- [ ] #4 A conformance suite passes for backlog-md and for a non-Backlog reference backend
- [ ] #5 Existing behavior is unchanged for a Backlog.md user (same ready output, same create id reservation, same record links)
<!-- AC:END -->
