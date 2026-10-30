---
id: RV-30
title: '[CORE-010] Telemetry: attempt duration counts idle time'
status: To Do
assignee: []
created_date: '2026-10-30 20:24'
labels:
  - P2
  - size-S
  - lane-core
milestone: m-5
dependencies:
  - RV-12
ordinal: 30000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
harvest computes duration_s as first-to-last session timestamp, so idle workers that keep logging inflate it (RV-7 and RV-12 each showed ~54 min for 1-3 min of work). Use active time (sum of gaps under a threshold, or first-to-last assistant turn).
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Duration excludes idle gaps; a fixture with a long idle tail shows the active time
- [ ] #2 Existing records are recomputed on the next harvest
<!-- AC:END -->
