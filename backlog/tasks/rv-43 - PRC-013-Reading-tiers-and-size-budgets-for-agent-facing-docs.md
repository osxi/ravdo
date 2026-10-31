---
id: RV-43
title: '[PRC-013] Reading tiers and size budgets for agent-facing docs'
status: In Progress
assignee:
  - '@rv43'
created_date: '2026-10-31 00:46'
updated_date: '2026-10-31 02:42'
labels:
  - P1
  - size-M
  - lane-process
milestone: m-8
dependencies: []
ordinal: 43000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
Keep what every worker reads small and what only a coordinator reads out of worker context.

## Scope
Tag process docs as worker or coordinator reading in the contract and AGENTS block. Add size budgets in ravdo.toml (entry docs, handoff, CIR, task description) and a lint that warns or fails past them. Worker contract names the exact files a worker reads.

## Verification
Lint tests; the generated AGENTS block stays within budget.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Worker contract lists the only docs a worker must read; coordinator-only docs are marked
- [ ] #2 [docs_budget] keys exist with defaults and a check job reports overruns
- [ ] #3 ravdo's own AGENTS.md, CLAUDE.md, handoffs and CIRs pass the lint
<!-- AC:END -->
