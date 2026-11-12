---
id: RV-76
title: '[CORE-042] Telemetry price refreshes survive upgrade'
status: In Progress
assignee:
  - '@codex'
created_date: '2026-10-31 04:18'
updated_date: '2026-11-12 02:42'
labels:
  - P2
  - size-S
  - lane-core
milestone: m-5
dependencies: []
priority: medium
type: bug
ordinal: 74000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-13: prices are managed data, so upgrade overwrites a local refresh. Needs RV-4.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 an applied price refresh persists across .ravdo/ravdo upgrade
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
Applied refreshes now write an unmanaged telemetry_prices.local.json override. Upgrade preserves it including --force, migrates an edited legacy seed, and installs skip release-local data. RED captured for refresh location, seed mutation and legacy upgrade refusal. Seven nearby full suites passed; final fast check and design candidate recorded in combined worker handoff.
<!-- SECTION:NOTES:END -->
