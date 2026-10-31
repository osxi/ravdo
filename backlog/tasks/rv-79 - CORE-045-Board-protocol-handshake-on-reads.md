---
id: RV-79
title: '[CORE-045] Board protocol handshake on reads'
status: To Do
assignee: []
created_date: '2026-10-31 04:25'
labels:
  - P3
  - size-S
  - lane-core
milestone: m-9
dependencies: []
ordinal: 77000
priority: low
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-59: board capabilities are negotiated lazily, so a wrong-protocol board is caught at install, init, passthrough and conformance but not on ready/list.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 ready against a protocol-2 board fails with an actionable error and still starts one process for a v1 board
<!-- AC:END -->
