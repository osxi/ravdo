---
id: RV-36
title: >-
  [CORE-013] Test the plugin signal-death exit code and time plugin calls in
  telemetry
status: Done
assignee:
  - '@rv36'
created_date: '2026-10-30 21:58'
updated_date: '2026-11-09 03:58'
labels:
  - P3
  - size-S
  - lane-core
milestone: m-3
dependencies: []
priority: low
type: chore
ordinal: 36000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
RV-28 left two gaps: the 128+N mapping for a signalled plugin is untested, and plugin calls are not timed like the [commands] passthroughs.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 A test kills a throwaway plugin with a signal and asserts the exit code
- [x] #2 A plugin call records a timing entry in telemetry, covered by a test
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Added a self-signalling throwaway plugin regression asserting 128+SIGTERM and failed timing. Plugin and override dispatch now reuse telemetry.timed with the command name, unchanged arguments, and full=false. Captured RED for missing timing entries; signal mapping already passed. Focused full dispatch (26 tests) and telemetry (11 tests) suites passed. Worker handoff: reports/rv-36-handoff.md.

Full verification: test --full passed (151 tests). test --full --jobs 4 exposed the existing RV-52 inherited RAVDO_JOBS isolation failure; no scope expansion. CLI signal regression exercises the running app; no visual surface changed.
<!-- SECTION:NOTES:END -->
