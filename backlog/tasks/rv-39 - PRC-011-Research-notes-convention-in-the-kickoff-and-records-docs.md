---
id: RV-39
title: '[PRC-011] Research notes convention in the kickoff and records docs'
status: Done
assignee:
  - '@rv39'
created_date: '2026-10-31 00:22'
updated_date: '2026-11-09 03:58'
labels:
  - P2
  - size-S
  - lane-process
milestone: m-4
dependencies: []
priority: medium
type: docs
ordinal: 39000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
Give investigation write-ups a home, docs/research/, and say how they feed decisions.

## Why (user value)
Spikes and decisions rest on findings. Without a convention they end up in task notes or chat and are lost.

## Scope
The kickoff playbook (RV-10) creates docs/research/ with a short README; the records and decisions docs say that a record cites its research note instead of repeating it; research notes are plain markdown with a date, the question, what was found and sources. Privacy scan applies.

## Out of scope
A tool for managing notes.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 Kickoff creates docs/research/ and its README
- [x] #2 records.md and decisions.md say records cite research notes
<!-- AC:END -->

## Comments

<!-- COMMENTS:BEGIN -->
created: 2026-10-31 03:22
---
Worker (feat/rv-39-research-notes): kickoff playbook gained a Research notes section and an exit-condition bullet for docs/research/README.md; records.md and decisions.md say a record cites its research note. Tests: tests/test_process_docs.py (RED then GREEN). Status left for the coordinator.
---
<!-- COMMENTS:END -->
