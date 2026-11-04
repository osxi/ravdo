---
id: RV-111
title: '[CORE-066] Keep the cache-write 5m/1h split and price the 1h rate'
status: In Progress
assignee:
  - '@rv111'
created_date: '2026-11-03 02:19'
updated_date: '2026-11-04 22:25'
labels:
  - P2
  - size-S
  - lane-core
milestone: m-5
dependencies: []
priority: medium
ordinal: 109000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up of RV-110: cost currently prices all cache writes at the 5-minute rate, understating cost.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Harvest keeps the 5m/1h cache-write split
- [ ] #2 cost_usd uses cache_write_long for 1h writes
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read and CIR linked in Final Summary
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks
<!-- DOD:END -->
