---
id: RV-239
title: '[PRC-089] Worker approve reads a bash comment as bash does'
status: Done
assignee:
  - '@rv239'
created_date: '2026-11-29 00:30'
updated_date: '2026-12-21 01:59'
labels:
  - P3
  - size-S
milestone: m-4
dependencies: []
priority: low
type: bug
ordinal: 236000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-230.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 with allow rule `python3 *`, `python3 #x` is not allowed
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
Approved by the human 2026-12-20 (interactive) as batch 11, wave 4, approvals lane: claude sonnet high. Cap differential runs at 4000 lines with a timeout.

Launched rv239: provider claude, model sonnet, effort high.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
A line with a comment is allowed only if allowed both with and without the comment's words (CIR-0223). Escalate-only under CDR-0010, so the worker's CDR candidate is recorded in the CIR, not as a new CDR. Follow-up RV-319 (PRC-145). Reachable: worker approve in normal use.
<!-- SECTION:FINAL_SUMMARY:END -->
