---
id: RV-166
title: '[CORE-072] Telemetry prices Codex cache writes when the log reports them'
status: In Progress
assignee:
  - '@rv166'
created_date: '2026-11-25 15:28'
updated_date: '2026-11-26 03:40'
labels:
  - P3
  - size-S
  - lane-core
milestone: m-8
dependencies: []
priority: low
type: feature
ordinal: 163000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-44 (CIR-0098): Codex logs cache_write_input_tokens; RV-44 records them in context but not in tokens.cache_write, so cost ignores them.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 a Codex attempt with `cache_write_input_tokens` puts them in `tokens.cache_write` without double counting input in `cost_usd`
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
Approved 2026-11-25 (batch of 12, wave 2): codex gpt-6.1-sol medium.

Launched rv166: provider codex, model gpt-6.1-sol, effort medium.
<!-- SECTION:NOTES:END -->
