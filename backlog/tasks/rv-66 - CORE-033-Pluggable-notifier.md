---
id: RV-66
title: '[CORE-033] Pluggable notifier'
status: Done
assignee:
  - '@claude'
created_date: '2026-10-31 02:43'
updated_date: '2026-11-09 03:58'
labels:
  - P1
  - size-M
  - lane-core
milestone: m-9
dependencies:
  - RV-59
priority: high
type: feature
ordinal: 66000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
RV-49 notifier gap: route worker BLOCKED, READY, dirty-handoff, idle and gone events through ADR-0007 after acceptance. Bundle stdout; project-selected external sinks must remain explicit opt-ins.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 Stdout and a synthetic BYO notifier pass event-shape, duplicate-event and failure tests; no external destination is enabled by default, and doctor reports the selected notifier.
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Worker: claude sonnet effort high (2026-11-02)

Notifier seam: notifier.py, notifier_stdout.py, notifier_conformance.py, ravdo-notifier-stdout plugin, worker.watch emit(), doctor, docs worker-notifiers.md. Core still prints every event line; the notifier is an additional delivery sink.
<!-- SECTION:NOTES:END -->
