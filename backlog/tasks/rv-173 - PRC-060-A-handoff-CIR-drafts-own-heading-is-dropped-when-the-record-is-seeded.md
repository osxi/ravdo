---
id: RV-173
title: >-
  [PRC-060] A handoff CIR draft's own heading is dropped when the record is
  seeded
status: In Progress
assignee:
  - '@rv173'
created_date: '2026-11-26 03:47'
updated_date: '2026-11-26 19:07'
labels:
  - P3
  - size-S
  - lane-process
milestone: m-4
dependencies: []
priority: low
type: feature
ordinal: 170000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-163 (CIR-0103): the RV-120 handoff draft began with '# CIR: ...', so CIR-0104 had two title headings until the coordinator removed one.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 records new cir --from-handoff on a draft that starts with a '# ' heading writes only the store's '# CIR-NNNN: Title' heading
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
Approved 2026-11-26 (batch of 12, wave 2): codex gpt-6.1-sol medium.

Launched rv173: provider codex, model gpt-6.1-sol, effort medium.
<!-- SECTION:NOTES:END -->
