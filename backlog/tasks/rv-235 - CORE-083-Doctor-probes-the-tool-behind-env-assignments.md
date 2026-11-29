---
id: RV-235
title: '[CORE-083] Doctor probes the tool behind env assignments'
status: In Progress
assignee:
  - '@rv235'
created_date: '2026-11-28 18:13'
updated_date: '2026-11-29 01:11'
labels:
  - P3
  - size-S
  - lane-core
milestone: m-4
dependencies: []
priority: low
ordinal: 232000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-214.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 with uvx absent, doctor reports missing uvx for a configured env UV_CACHE_DIR=.uv-cache uvx command
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read and CIR linked in Final Summary
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks
<!-- DOD:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Approved 2026-11-28 (batch of 12, wave 4): codex gpt-6.1-sol medium.

Launched rv235: provider codex, model gpt-6.1-sol, effort medium.
<!-- SECTION:NOTES:END -->
