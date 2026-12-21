---
id: RV-318
title: >-
  [PRC-143] Worker approve judges a path after punctuation in a long option or a
  word with no dash
status: Done
assignee:
  - '@rv318'
created_date: '2026-12-21 01:00'
updated_date: '2026-12-21 18:25'
labels:
  - P3
  - size-S
milestone: m-4
dependencies: []
priority: low
type: feature
ordinal: 315000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-278.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 `python3 scripts/x.py --p=a,/etc/x` and `python3 scripts/x.py @/etc/x` escalate under `allow = ["python3 scripts/*"]`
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
Batch 12 (approved by the human 2026-12-21 via AskUserQuestion): approvals lane W3, claude sonnet high.

Launched rv318: provider claude, model sonnet, effort high.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
CIR-0233 (docs/records/cir/0233-rv-318-worker-approve-judges-a-path-after-punctuation-in-a-long-option-or-a-word-with-no-dash.md). Follow-up RV-331.
<!-- SECTION:FINAL_SUMMARY:END -->
