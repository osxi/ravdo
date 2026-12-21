---
id: RV-278
title: >-
  [PRC-117] Worker approve judges a path attached after punctuation in a short
  option
status: Done
assignee:
  - '@rv278'
created_date: '2026-11-29 22:17'
updated_date: '2026-12-21 01:00'
labels:
  - P3
  - size-S
milestone: m-4
dependencies: []
priority: low
type: bug
ordinal: 275000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-258.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 `python3 scripts/x.py -Wl,/etc/x` escalates under `allow = ["python3 scripts/*"]`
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
Approved by the human 2026-12-20 (interactive) as batch 11, wave 3, approvals lane: claude sonnet high. Cap differential runs at 4000 lines with a timeout.

Launched rv278: provider claude, model sonnet, effort high.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
worker approve escalates a path after punctuation in a short option, e.g. -Wl,/etc/x (CIR-0221). Escalate-only (CDR-0010, CDR-0012); some harmless words now escalate (git diff -B50%/70%). Follow-up RV-318 (PRC-143). Reachable: worker approve in normal use.
<!-- SECTION:FINAL_SUMMARY:END -->
