---
id: RV-211
title: >-
  [PRC-077] Ship the changelog heading guard to downstream projects that get the
  union rule
status: Done
assignee:
  - '@rv211'
created_date: '2026-11-27 04:17'
updated_date: '2026-11-28 17:39'
labels:
  - P3
  - size-S
milestone: m-4
dependencies: []
priority: low
type: feature
ordinal: 208000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-188.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 in a project made by ravdo init, check fails when its [project] changelog has two Unreleased headings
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
Approved 2026-11-27 (batch of 12, wave 2): claude sonnet medium. After RV-202 (init).

Launched rv211: provider claude, model sonnet, effort medium.

review-debt (coordinator 2026-11-27): judge the two CDR candidates in CIR: all three heading rules (count, order, blank line) run downstream, so an oldest-first changelog or one with no blank line above a heading fails check; and the guard is a built-in quick step on [project] changelog whose only opt-out (changelog = "") also drops the union rule (follow-up PRC-081).

2026-11-28 human: accepted all three heading rules downstream and the built-in step; wants a separate opt-out that keeps the union rule (RV-223, now ready). review-debt cleared.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
CIR-0142 (docs/records/cir/0142-rv-211-check-guards-the-headings-of-the-project-s-changelog.md). Follow-ups: RV-222 RV-223 RV-224 .
<!-- SECTION:FINAL_SUMMARY:END -->
