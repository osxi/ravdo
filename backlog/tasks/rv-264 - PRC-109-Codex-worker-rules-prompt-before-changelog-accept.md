---
id: RV-264
title: '[PRC-109] Codex worker rules prompt before changelog accept'
status: Done
assignee:
  - '@rv264'
created_date: '2026-11-29 04:11'
updated_date: '2026-11-29 20:25'
labels:
  - P2
  - size-S
milestone: m-4
dependencies: []
priority: medium
type: feature
ordinal: 261000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-241.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 a Codex execpolicy check or captured run with the shipped rules shows `.ravdo/ravdo changelog accept 1.2.0` needs approval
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
Approved 2026-11-29 (batch 8 of 12, wave 1): codex gpt-6.1-sol medium. Both .ravdo/ravdo changelog and ./.ravdo/ravdo changelog must prompt; today the second form matches no rule. A scratch prompt rule for the first form gave decision prompt (codex-cli 0.172.0). Tests that call codex skip when it is absent. If the sandbox blocks codex execpolicy, say so in the handoff; the coordinator runs it.

Launched rv264: provider codex, model gpt-6.1-sol, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Shipped Codex worker rules prompt before .ravdo/ravdo changelog and ./.ravdo/ravdo changelog, checked with codex execpolicy. CIR-0175. No follow-ups.
<!-- SECTION:FINAL_SUMMARY:END -->
