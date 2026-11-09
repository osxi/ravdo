---
id: RV-57
title: '[CORE-024] Worker task title through the board backend'
status: Done
assignee:
  - '@rv57'
created_date: '2026-10-31 01:35'
updated_date: '2026-11-09 03:58'
labels:
  - P2
  - size-S
  - lane-core
milestone: m-9
dependencies: []
priority: medium
type: feature
ordinal: 57000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
From RV-29 (finishes its AC 2): ravdo worker launch reads the task title with the board backend's get verb instead of the Backlog CLI, so a project on another backend can launch workers.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 worker.py has no npx or backlog.md reference and the worker tests run against a fake backend instead of a fake npx
<!-- AC:END -->
