---
id: RV-31
title: '[PRC-006] Bring delegation and worker-contract docs to full parity'
status: Done
assignee:
  - '@worker'
created_date: '2026-10-30 21:14'
updated_date: '2026-11-09 03:58'
labels:
  - P1
  - size-M
  - lane-process
milestone: m-4
dependencies:
  - RV-7
priority: high
type: docs
ordinal: 31000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
RV-7 shipped a thin version. Add what the source workflow documents and RV-7 omitted: the contract's missing rules (decide inside scope and record under Deviations, ask only outside it; no process kills by pattern; run the full test for suites near a behavior change; fast check with limited jobs and the two-budget-failures rule; follow-ups each with an acceptance criterion; commit everything before replying, then HANDOFF COMPLETE as the last line; reports/ for the handoff); the correction-round text; hotspot rule (never two workers on one hotspot, from [hotspots]); the approval table with a Provider column and recording the choice in task notes and the CIR; the Codex section (explicit model and effort, capacity versus usage-limit handling, never accept a downgrade offer, one at a time, rules file); the Herdr monitor semantics; the context-keeping section. Config-driven: no model names, keys checked by the existing doc test.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 worker-contract.md template contains every standing rule above and the correction-round text
- [x] #2 delegation.md has the hotspot rule, Provider column, Codex section and monitor semantics, all via config keys
- [x] #3 The doc test still passes and no model name or source-project name appears
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Claimed by coordinator 2026-10-30. Provider claude, model sonnet (standard tier), effort medium.
<!-- SECTION:NOTES:END -->
