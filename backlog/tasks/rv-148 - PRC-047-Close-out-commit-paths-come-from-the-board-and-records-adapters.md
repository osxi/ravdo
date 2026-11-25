---
id: RV-148
title: '[PRC-047] Close-out commit paths come from the board and records adapters'
status: In Progress
assignee:
  - '@rv148'
created_date: '2026-11-13 01:28'
updated_date: '2026-11-25 02:47'
labels:
  - P3
  - size-S
  - lane-process
milestone: m-4
dependencies: []
priority: low
type: feature
ordinal: 145000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-141: BOARD_PATHS is the constant (backlog, docs/records).
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 A project with a non-default board or records location gets its paths committed by worker finish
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
Launched rv148: provider claude, model opus, effort medium.
<!-- SECTION:NOTES:END -->

## Open questions

- [x] How do adapters report their paths? An optional `paths` list in each adapter's capabilities answer; finish falls back to backlog and docs/records when absent; no protocol version bump; coordinator proposes a CDR (human 2026-11-24).
