---
id: RV-36
title: >-
  [CORE-013] Test the plugin signal-death exit code and time plugin calls in
  telemetry
status: In Progress
assignee:
  - '@rv36'
created_date: '2026-10-30 21:58'
updated_date: '2026-10-31 01:46'
labels:
  - P3
  - size-S
  - lane-core
milestone: m-3
dependencies: []
ordinal: 36000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
RV-28 left two gaps: the 128+N mapping for a signalled plugin is untested, and plugin calls are not timed like the [commands] passthroughs.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 A test kills a throwaway plugin with a signal and asserts the exit code
- [ ] #2 A plugin call records a timing entry in telemetry, covered by a test
<!-- AC:END -->
