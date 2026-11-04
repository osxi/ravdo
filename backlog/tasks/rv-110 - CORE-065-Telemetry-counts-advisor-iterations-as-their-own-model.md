---
id: RV-110
title: '[CORE-065] Telemetry counts advisor iterations as their own model'
status: Done
assignee:
  - '@claude'
created_date: '2026-11-03 02:07'
updated_date: '2026-11-04 22:20'
labels:
  - P1
  - size-S
  - lane-core
  - bug
milestone: m-3
dependencies: []
priority: high
ordinal: 108000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Claude Code's /advisor adds advisor_message iterations (other model, e.g. opus) inside assistant usage. Top-level input/output totals exclude them, so harvest undercounts tokens and cost and hides advisor use. Observed in the RV-105 worker session 2026-11-02. See framework/lib/ravdo/telemetry/sources.py (usage parsing near line 108) and report.py.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 Harvest sums usage.iterations of type advisor_message per advisor model, separate from the worker model
- [x] #2 Report cost includes advisor tokens priced by their model and shows an advisor column or dimension
- [x] #3 A synthetic session fixture with advisor iterations is covered by tests; sessions without advisor are unchanged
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
Worker: claude sonnet effort high (2026-11-02)

Advisor iterations summed per model into attempt.advisor; report adds advisor_tokens and cost_usd. Exact-id prices only (dated ids: RV-75).
<!-- SECTION:NOTES:END -->
