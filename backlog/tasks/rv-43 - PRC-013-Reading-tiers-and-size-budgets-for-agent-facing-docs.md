---
id: RV-43
title: '[PRC-013] Reading tiers and size budgets for agent-facing docs'
status: Done
assignee:
  - '@rv43'
created_date: '2026-10-31 00:46'
updated_date: '2026-11-09 03:58'
labels:
  - P1
  - size-M
  - lane-process
milestone: m-8
dependencies: []
priority: high
type: docs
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
- [x] #1 Worker contract lists the only docs a worker must read; coordinator-only docs are marked
- [x] #2 [docs_budget] keys exist with defaults and a check job reports overruns
- [x] #3 ravdo's own AGENTS.md, CLAUDE.md, handoffs and CIRs pass the lint
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Worker reading is enumerated in the contract and managed AGENTS block; all process docs carry tiers. Added docs-budget command and mandatory check step with word-count defaults and tests for boundaries, ignored handoffs, task bodies, invalid settings and backend/read failures. RED captured before implementation; targeted full budget suite passes (8 tests). Repository docs-budget reports clean. Final verification and CIR draft are in reports/rv-43-handoff.md; coordinator retains Done transition.
<!-- SECTION:NOTES:END -->
