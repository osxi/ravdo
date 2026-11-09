---
id: RV-35
title: '[PRC-008] Config key for the Codex retry cap'
status: Done
assignee:
  - '@claude'
created_date: '2026-10-30 21:50'
updated_date: '2026-11-09 03:58'
labels:
  - P3
  - size-S
  - lane-process
milestone: m-4
dependencies: []
priority: low
type: feature
ordinal: 35000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
delegation.md says re-prompt a capped number of times on a capacity error, but no config key exists.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 A policy key sets the cap and defaults in config.py
- [x] #2 delegation.md names the key and the doc test checks it
<!-- AC:END -->
