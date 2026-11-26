---
id: RV-180
title: '[EN-008] Parallel CHANGELOG entries merge without a conflict'
status: Done
assignee:
  - '@rv180'
created_date: '2026-11-26 04:13'
updated_date: '2026-11-26 18:44'
labels:
  - P2
  - size-S
  - lane-core
milestone: m-4
dependencies: []
priority: medium
type: chore
ordinal: 177000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Seen twice in the 2026-11-25 batch (RV-168 after RV-120, RV-152 after RV-160): every slice appends under ## Unreleased, so worker finish stops on framework/CHANGELOG.md and the coordinator keeps both sides by hand. A .gitattributes merge=union rule for that file (and the scaffold's) would avoid it.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 Two branches that each add an Unreleased entry merge with no conflict and keep both entries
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
Approved 2026-11-26 (batch of 12, wave 1): claude haiku medium.

Launched rv180: provider claude, model haiku, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
CIR-0115. Root .gitattributes merge=union on framework/CHANGELOG.md; follow-ups RV-187, RV-188. Reachable in any clone of this repo.
<!-- SECTION:FINAL_SUMMARY:END -->
