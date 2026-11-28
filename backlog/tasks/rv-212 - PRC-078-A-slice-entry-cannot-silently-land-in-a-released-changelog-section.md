---
id: RV-212
title: '[PRC-078] A slice entry cannot silently land in a released changelog section'
status: Done
assignee:
  - '@rv212'
created_date: '2026-11-27 04:17'
updated_date: '2026-11-28 17:39'
labels:
  - P3
  - size-S
milestone: m-4
dependencies: []
priority: low
type: feature
ordinal: 209000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-188.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 a test shows that when a release merges before a slice, with a fresh Unreleased heading added above the version or the slice entry at the section end, the entry ends under Unreleased or the check or release procedure fails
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
Approved 2026-11-27 (batch of 12, wave 3): claude sonnet high. After RV-211 (changelog guard).

Launched rv212: provider claude, model sonnet, effort high.

review-debt (coordinator 2026-11-27): judge the two CDR candidates: the git tag v<version> is the baseline for a released section (no tag, no guard; 'release' read as 'tagged'), and any new non-blank line in a released section fails check with no override (rewording released notes now fails; follow-up PRC-083).

2026-11-28 human: accepted as built: the git tag is the released-section baseline ('release' means tagged), strict line comparison, no override for now (RV-228, RV-229 stay follow-ups). review-debt cleared.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
CIR-0144 (docs/records/cir/0144-rv-212-a-slice-entry-cannot-silently-land-in-a-released-changelog-section.md). Follow-ups: RV-228 RV-229 .
<!-- SECTION:FINAL_SUMMARY:END -->
