---
id: RV-312
title: >-
  [PRC-139] Worker approve denies a denied command inside any `$(...)` or
  backtick line
status: Done
assignee:
  - '@rv312'
created_date: '2026-12-20 23:17'
updated_date: '2026-12-21 17:09'
labels:
  - P2
  - size-M
milestone: m-4
dependencies: []
priority: medium
type: feature
ordinal: 309000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-300.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 `cat a $(git push)` and `` cat a `git push` `` get verdict deny, not escalate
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
Batch 12 (approved by the human 2026-12-21 via AskUserQuestion): approvals lane W1, claude sonnet high. Cap differential runs (4000 lines, with a timeout).

Launched rv312: provider claude, model sonnet, effort high.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
CIR-0227 (docs/records/cir/0227-rv-312-worker-approve-denies-a-denied-command-on-a-substitution-line.md). Follow-ups RV-324..RV-327.
<!-- SECTION:FINAL_SUMMARY:END -->
