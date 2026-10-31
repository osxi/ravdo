---
id: RV-66
title: '[CORE-033] Pluggable notifier'
status: To Do
assignee: []
created_date: '2026-10-31 02:43'
updated_date: '2026-10-31 02:44'
labels:
  - P1
  - size-M
  - lane-core
milestone: m-9
dependencies:
  - RV-59
ordinal: 66000
priority: high
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
RV-49 notifier gap: route worker BLOCKED, READY, dirty-handoff, idle and gone events through ADR-0007 after acceptance. Bundle stdout; project-selected external sinks must remain explicit opt-ins.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Stdout and a synthetic BYO notifier pass event-shape, duplicate-event and failure tests; no external destination is enabled by default, and doctor reports the selected notifier.
<!-- AC:END -->
