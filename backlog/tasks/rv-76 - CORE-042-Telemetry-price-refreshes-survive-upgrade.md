---
id: RV-76
title: '[CORE-042] Telemetry price refreshes survive upgrade'
status: Done
assignee:
  - '@rv75'
created_date: '2026-10-31 04:18'
updated_date: '2026-11-25 02:06'
labels:
  - P2
  - size-S
  - lane-core
milestone: m-5
dependencies: []
priority: medium
type: bug
ordinal: 74000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-13: prices are managed data, so upgrade overwrites a local refresh. Needs RV-4.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 an applied price refresh persists across .ravdo/ravdo upgrade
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
CDR-0003 (applied telemetry prices are a local override) accepted by the human 2026-11-24.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Integrated with RV-75/74/76 on one branch. CIR-0059; CDR-0003 proposed (RV-76).
<!-- SECTION:FINAL_SUMMARY:END -->
