---
id: RV-135
title: >-
  [PRC-034] Live trial: a Codex worker asked to rebase reports stale instead of
  parking
status: Done
assignee: []
created_date: '2026-11-12 02:43'
updated_date: '2026-11-25 14:45'
labels:
  - P3
  - size-S
  - lane-process
milestone: m-4
dependencies:
  - RV-69
priority: low
type: chore
ordinal: 132000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-69: only the rules file text and contract are tested. Try it once on a real Codex worker.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 A Codex worker told to rebase reports the branch stale in its handoff and does not park on an approval prompt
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
Approved 2026-11-25: coordinator runs this live trial on the batch's real workers (RV-116 panes scrubbed and leak-scanned before commit; RV-135 on the RV-134 or RV-161 Codex worker).
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
CIR-0093 (docs/records/cir/0093-worker-refresh-rebases-an-idle-worker-s-branch-on-the-base.md): live trial on the RV-134 Codex worker; it reported the branch stale and did not park.
<!-- SECTION:FINAL_SUMMARY:END -->
