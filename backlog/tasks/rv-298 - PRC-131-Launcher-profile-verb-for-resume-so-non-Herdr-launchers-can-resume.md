---
id: RV-298
title: '[PRC-131] Launcher profile verb for resume so non-Herdr launchers can resume'
status: Done
assignee: []
created_date: '2026-12-14T00:03:00Z'
updated_date: '2026-12-23T21:25:24Z'
field_updated_at:
  content: '2026-12-23T21:25:24.813Z'
labels:
  - P3
  - size-S
milestone: m-4
dependencies: []
priority: low
type: feature
ordinal: 295000
workflow_history:
  - at: '2026-12-23T21:25:24Z'
    checked: {ac: [1]}
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-290.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 `worker resume` works with a BYO launcher that lists the verb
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
Criterion met by RV-346 (merge 6de3384).
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Pruned 2026-12-22 in RV-336 (plan approved by the human). Folded into RV-346, which carries the criteria.
<!-- SECTION:FINAL_SUMMARY:END -->
