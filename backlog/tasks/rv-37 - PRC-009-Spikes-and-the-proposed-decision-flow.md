---
id: RV-37
title: '[PRC-009] Spikes and the proposed-decision flow'
status: In Progress
assignee:
  - '@rv37'
created_date: '2026-10-31 00:22'
updated_date: '2026-10-31 02:42'
labels:
  - P1
  - size-M
  - lane-process
milestone: m-4
dependencies: []
priority: medium
ordinal: 37000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
Define the spike task and the decision flow that produces CDRs and ADRs, so records come from a named step instead of from someone noticing.

## Why (user value)
Today nothing says when a CDR is written, who writes it, or how a human accepts it, so none get written. A choice that could be undone by accident is lost.

## Scope
A process doc (decisions.md) covering: spike tasks (a time-boxed question that ends in a record, not a feature); a record status of proposed until the human accepts it, with the acceptance noted in the record and the task; planning sessions that draft ADRs/CDRs before work is split into tasks; filing follow-up tasks with criteria at the moment a decision is accepted; a CDR candidates section in the handoff and a coordinator step at integration to promote or dismiss each one with a reason; the spike task template; a fork-gate link (a proposed record waiting on the human counts as a fork). Wire the handoff section into worker-contract.md and the integration steps (RV-11).

## Out of scope
Generating records automatically; judging what is worth recording.

## Verification
Doc test for config keys and model-neutral wording; a records test that a proposed record is listed as waiting in the index and by ready.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 decisions.md defines the spike task, the proposed-to-accepted flow and who accepts
- [ ] #2 worker-contract.md handoff has a CDR candidates section and the integration steps promote or dismiss each
- [ ] #3 A spike task template exists and the records tool uses it
- [ ] #4 ready lists proposed records as waiting on the human, covered by a test
<!-- AC:END -->
