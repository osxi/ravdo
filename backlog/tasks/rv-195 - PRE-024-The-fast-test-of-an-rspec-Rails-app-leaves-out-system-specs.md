---
id: RV-195
title: '[PRE-024] The fast test of an rspec Rails app leaves out system specs'
status: Done
assignee:
  - '@rv195'
created_date: '2026-11-26T20:11:00Z'
updated_date: '2026-12-23T19:53:11Z'
field_updated_at:
  status: '2026-12-23T19:53:11.254Z'
  content: '2026-12-23T19:53:11.254Z'
labels:
  - P3
  - size-S
milestone: m-6
dependencies: []
priority: low
type: feature
ordinal: 192000
workflow_history:
  - at: '2026-12-23T19:53:11Z'
    from: In Progress
    status: Done
    checked: {ac: [1], dod: [1, 2, 3, 4, 5]}
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-182.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 in an rspec Rails project `ravdo test` does not run `spec/system` and `ravdo test --full` does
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
Launched rv195: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
The rails preset's fast test leaves out spec/system; --full runs it. Merge 11a41e6; full check and CI green, and the exclude flag confirmed with real rspec 3.13.7. Existing projects must add test_full on upgrade; the doctor warning for that is [PRE-056]. Not verified: a real project upgrade.
<!-- SECTION:FINAL_SUMMARY:END -->
