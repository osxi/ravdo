---
id: RV-315
title: '[PRC-140] Worker approve reads the message of `git commit --message` as text'
status: Done
assignee:
  - '@rv315'
created_date: '2026-12-21 00:08'
updated_date: '2026-12-21 17:52'
labels:
  - P3
  - size-S
milestone: m-4
dependencies: []
priority: low
type: feature
ordinal: 312000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-305.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 `git commit --message "/api returns 404"` and `--message=/api` are not denied while `git commit --file /etc/x` still is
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
Batch 12 (approved by the human 2026-12-21 via AskUserQuestion): approvals lane W2, bundled with RV-316 on one branch, claude sonnet high.

Launched rv315: provider claude, model sonnet, effort high.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
CIR-0230 (docs/records/cir/0230-rv-315-rv-316-worker-approve-reads-message-text-and-more-valueless-commit-options.md). CDR-0025 extended (dated update line, accepted by the human).
<!-- SECTION:FINAL_SUMMARY:END -->
