---
id: RV-60
title: '[CORE-027] Pluggable records store'
status: In Progress
assignee:
  - '@rv60'
created_date: '2026-10-31 02:43'
updated_date: '2026-10-31 04:38'
labels:
  - P1
  - size-M
  - lane-core
milestone: m-9
dependencies:
  - RV-59
ordinal: 60000
priority: high
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
RV-49 records-store gap: introduce a records profile and selector per ADR-0007 after acceptance. Keep Markdown files as bundled default; route new, sync, check and board record views through the store without leaking file layout into core.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Bundled Markdown and a synthetic BYO store pass the same list/get/create/validate/sync tests, including numbering, status and board-view behavior; doctor reports the selected store.
<!-- AC:END -->
