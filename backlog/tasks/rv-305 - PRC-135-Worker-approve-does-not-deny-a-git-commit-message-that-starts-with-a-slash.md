---
id: RV-305
title: >-
  [PRC-135] Worker approve does not deny a git commit message that starts with a
  slash
status: Done
assignee:
  - '@rv305'
created_date: '2026-12-19 22:55'
updated_date: '2026-12-21 15:33'
labels:
  - P3
  - size-S
milestone: m-4
dependencies: []
priority: low
type: feature
ordinal: 302000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-279.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 `git commit -m "/api returns 404"` is not denied while `git commit -F /etc/x` is still not allowed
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
Approved by the human 2026-12-20 (interactive) as batch 11, wave 2, approvals lane: claude sonnet high. Cap differential runs at 4000 lines with a timeout.

Launched rv305: provider claude, model sonnet, effort high.

Human accepted CDR-0025 as built 2026-12-21 (interactive); review-debt cleared.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
git commit -m "/api returns 404" allowed; -F /etc/x still denies (CIR-0218). Loosens the outside-worktree deny: CDR-0025 proposed, review-debt for the human. Follow-ups RV-315 (PRC-140), RV-316 (PRC-141). Reachable: worker approve in normal use.
<!-- SECTION:FINAL_SUMMARY:END -->
