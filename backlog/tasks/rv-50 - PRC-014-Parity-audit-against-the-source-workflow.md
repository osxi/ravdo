---
id: RV-50
title: '[PRC-014] Parity audit against the source workflow'
status: Done
assignee:
  - '@rv50'
created_date: '2026-10-31 00:47'
updated_date: '2026-11-09 03:59'
labels:
  - P0
  - size-L
  - lane-process
milestone: m-4
dependencies: []
priority: high
type: spike
ordinal: 50000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
Reach 1:1 with the workflow ravdo was extracted from before extending it.

## Scope
Read-only pass over the source project's AGENTS.md, CLAUDE.md, docs/process/, tools/ (dev, worker scripts, telemetry, records, board) and lessons. Produce a checklist of every rule, command, flag, monitor event and doc section; map each to ravdo (done, task id, or deliberately dropped with reason). Open tasks for gaps. Put no origin details in the repo: describe things generically.

## Verification
Checklist committed under docs/ with no unmapped rows.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 Checklist maps each source rule, command and doc section to done, a task id, or a stated drop
- [x] #2 Every gap has a task with acceptance criteria and a milestone
- [x] #3 Leak check passes on the checklist
<!-- AC:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
CIR-0013. Follow-ups RV-80 to RV-84.
<!-- SECTION:FINAL_SUMMARY:END -->
