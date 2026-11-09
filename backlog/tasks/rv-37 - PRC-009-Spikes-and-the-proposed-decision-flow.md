---
id: RV-37
title: '[PRC-009] Spikes and the proposed-decision flow'
status: Done
assignee:
  - '@rv37'
created_date: '2026-10-31 00:22'
updated_date: '2026-11-09 03:58'
labels:
  - P1
  - size-M
  - lane-process
milestone: m-4
dependencies: []
priority: high
type: docs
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
- [x] #1 decisions.md defines the spike task, the proposed-to-accepted flow and who accepts
- [x] #2 worker-contract.md handoff has a CDR candidates section and the integration steps promote or dismiss each
- [x] #3 A spike task template exists and the records tool uses it
- [x] #4 ready lists proposed records as waiting on the human, covered by a test
<!-- AC:END -->

## Implementation Plan

<!-- SECTION:PLAN:BEGIN -->
Add regression tests for proposed records in the index and ready, the spike template command, and decision-flow docs; capture RED. Implement waiting visibility and template output; document planning, spikes, acceptance, handoff candidates and integration review. Run full tests, inspect CLI output, update task, format and fast check, commit and write worker handoff.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Implemented decisions.md, a decision-review integration section for RV-11 to extend, candidate handoff wiring, records template spike, acceptance fields, and proposed-record waiting visibility in ready/index. RED: test --full failed with 3 failures and 3 errors for missing docs/template/waiting labels. GREEN: test --full ran 166 tests, OK. Inspected spike template and ready through the CLI, including a synthetic proposed-record fixture. In-scope choices: template output is read-only and board creation stays in backlog task create; integration.md contains only the RV-37 decision steps, leaving the wider procedure to RV-11. Human acceptance and consuming-project installation remain unverified; final format/check result is in the worker handoff. Status stays In Progress for coordinator review.
<!-- SECTION:NOTES:END -->
