---
id: RV-110
title: '[CORE-065] Telemetry counts advisor iterations as their own model'
status: Done
assignee:
  - '@claude'
created_date: '2026-11-03 02:07'
updated_date: '2026-11-09 03:59'
labels:
  - P1
  - size-S
  - lane-core
  - bug
milestone: m-3
dependencies: []
priority: high
type: bug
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
- [x] #1 check --full is green
- [x] #2 Privacy scan is clean
- [x] #3 Worker handoff read and CIR linked in Final Summary
- [x] #4 Docs updated if behavior changed
- [x] #5 Follow-ups filed as tasks
<!-- DOD:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Worker: claude sonnet effort high (2026-11-02)

Advisor iterations summed per model into attempt.advisor; report adds advisor_tokens and cost_usd. Exact-id prices only (dated ids: RV-75).

RV-112 reconcile (2026-11-08): #1 check --full green (57s, CIR-0029), privacy included; #3 Final Summary added with CIR-0029; #4 telemetry-store.md updated; #5 RV-74, RV-75, RV-111 filed.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Merged. Telemetry harvests advisor iterations as their own model and prices them. See CIR-0029.
<!-- SECTION:FINAL_SUMMARY:END -->
