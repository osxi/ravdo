---
id: RV-346
title: '[CORE-090] Headless launcher: run workers without Herdr'
status: Done
assignee:
  - '@rv346'
created_date: '2026-12-21T19:23:00Z'
updated_date: '2026-12-23T21:25:22Z'
field_updated_at:
  status: '2026-12-23T21:25:22.848Z'
  assignee: '2026-12-23T19:53:23.594Z'
  content: '2026-12-23T21:25:22.848Z'
labels:
  - P2
  - size-L
  - lane-core
milestone: m-11
dependencies:
  - RV-342
priority: medium
type: feature
ordinal: 343000
workflow_history:
  - at: '2026-12-23T19:53:23Z'
    from: To Do
    status: In Progress
  - at: '2026-12-23T21:25:22Z'
    from: In Progress
    status: Done
    checked: {ac: [1, 2, 3, 4, 5], dod: [1, 2, 3, 4, 5]}
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Herdr becomes optional. RV-115 and RV-298 fold in here.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 worker launch can start a detached `claude -p --permission-mode dontAsk` or `codex exec` in a worktree
- [x] #2 finish, resume and corrections stop calling Herdr directly
- [x] #3 Pilot target met and recorded: at most one escalation per worker-hour
- [x] #4 RV-115 and RV-298 criteria are met or closed with a pointer
- [x] #5 README drops "Herdr required for now"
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
Filed 2026-12-21 from the reviewed go-public plan (human decisions 2026-12-21: accept contributions, keep full history, OS sandbox is the worker boundary, Herdr optional with a headless fallback, long-tail tasks close as won't-fix with a documented limit, S1 lands shortly after the flip).

Folded in from RV-115 (RV-336): ravdo worker conformance exercises both verbs when the launcher lists them and skips them otherwise

Folded in from RV-298 (RV-336): `worker resume` works with a BYO launcher that lists the verb
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Workers run without Herdr as background processes (CDR-0041). Merge 6de3384, macOS test fix ccfa468; full check and CI green. Real pilot in CIR-0260: three workers, 0.86 worker-hours, no escalation. Not verified: a real headless Codex worker.
<!-- SECTION:FINAL_SUMMARY:END -->
