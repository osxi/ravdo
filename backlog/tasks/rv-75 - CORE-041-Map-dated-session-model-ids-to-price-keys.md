---
id: RV-75
title: '[CORE-041] Map dated session model ids to price keys'
status: In Progress
assignee:
  - '@codex'
created_date: '2026-10-31 04:18'
updated_date: '2026-11-12 02:35'
labels:
  - P2
  - size-S
  - lane-core
milestone: m-5
dependencies: []
priority: medium
type: feature
ordinal: 73000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-13.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 a session model like claude-sonnet-5-5-<date> resolves to claude-sonnet-5-5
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
Implemented exact-first price lookup with compact and ISO session date fallback. RED captured for both suffix forms; full telemetry suites and fast gate recorded in worker handoff. No decision records referenced.
<!-- SECTION:NOTES:END -->
