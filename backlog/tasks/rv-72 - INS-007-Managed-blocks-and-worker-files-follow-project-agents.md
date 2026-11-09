---
id: RV-72
title: '[INS-007] Managed blocks and worker files follow [project] agents'
status: In Progress
assignee:
  - '@rv72'
created_date: '2026-10-31 04:16'
updated_date: '2026-11-09 03:53'
labels:
  - P2
  - size-M
  - lane-install
milestone: m-3
dependencies: []
priority: medium
ordinal: 70000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-3: agents is recorded in ravdo.toml but does not yet change what is installed.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 init with --agents codex writes no Claude-only files, and --agents claude writes no Codex-only files
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Wave 2 (2026-11-08): claude sonnet high, launched without HERDR_WS.
<!-- SECTION:NOTES:END -->
