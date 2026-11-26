---
id: RV-163
title: '[PRC-053] A CIR seeded from a handoff starts with its title heading'
status: In Progress
assignee:
  - '@rv163'
created_date: '2026-11-25 14:02'
updated_date: '2026-11-26 03:27'
labels:
  - P3
  - size-S
  - lane-process
milestone: m-4
dependencies: []
priority: low
type: feature
ordinal: 160000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-139 (CIR-0088): records new cir --from-handoff stores the draft verbatim, so the record has no '# CIR-NNNN: Title' heading and no notes sections; the coordinator adds them by hand. Store conformance requires the body to round-trip, so the store must add them (e.g. a create option).
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 A CIR made with --from-handoff begins with '# CIR-NNNN: Title' and ends with the worker and coordinator notes headings, and records store conformance still passes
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
Approved 2026-11-25 (batch of 12, wave 1): codex gpt-6.1-sol medium.

Launched rv163: provider codex, model gpt-6.1-sol, effort medium.
<!-- SECTION:NOTES:END -->
