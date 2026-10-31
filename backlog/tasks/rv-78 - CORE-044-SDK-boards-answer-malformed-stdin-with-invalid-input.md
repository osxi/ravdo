---
id: RV-78
title: '[CORE-044] SDK boards answer malformed stdin with invalid-input'
status: To Do
assignee: []
created_date: '2026-10-31 04:25'
labels:
  - P3
  - size-S
  - lane-core
milestone: m-9
dependencies: []
ordinal: 76000
priority: low
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-59.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 An SDK board given non-JSON stdin for create exits 1 with {error, code: invalid-input}, and a shared conformance check covers it
<!-- AC:END -->
