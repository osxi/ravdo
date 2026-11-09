---
id: RV-58
title: '[CORE-025] One-call board snapshot for subprocess backends'
status: Done
assignee:
  - '@rv58'
created_date: '2026-10-31 01:35'
updated_date: '2026-11-09 03:58'
labels:
  - P3
  - size-S
  - lane-core
milestone: m-9
dependencies: []
priority: low
type: feature
ordinal: 58000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
From RV-29: ready makes three backend calls (list, milestones, validate).
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 ready with a subprocess backend starts at most one backend process, measured with a counting fake backend
<!-- AC:END -->
