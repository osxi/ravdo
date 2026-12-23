---
id: RV-347
title: '[DOC-005] Docs diet before the flip'
status: Done
assignee:
  - '@rv347'
created_date: '2026-12-21T19:23:00Z'
updated_date: '2026-12-23T22:40:53Z'
field_updated_at:
  status: '2026-12-23T22:40:53.926Z'
  assignee: '2026-12-23T22:09:06.960Z'
  content: '2026-12-23T22:40:53.926Z'
labels:
  - P3
  - size-M
  - lane-docs
milestone: m-11
dependencies: []
priority: low
type: docs
ordinal: 344000
workflow_history:
  - at: '2026-12-23T22:09:06Z'
    from: To Do
    status: In Progress
  - at: '2026-12-23T22:40:53Z'
    from: In Progress
    status: Done
    checked: {ac: [1, 2, 3, 4], dod: [1, 2, 3, 4, 5]}
---

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 parity-checklist.md and its test are dropped
- [x] #2 The two lessons.md files are merged
- [x] #3 worker-approvals.md is rewritten for the sandbox boundary
- [x] #4 .gitignore and the dated ravdo.toml comments are trimmed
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

Moved before the flip (human, 2026-12-23: finish the backlog first). It does not need RV-344.

Launched rv347: provider claude, model opus, effort high.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
The parity checklist and the empty project lessons file are gone, worker-approvals.md is a third as long and starts from the sandbox boundary, .gitignore and ravdo.toml are trimmed. Merge 554d794; full check green and every hosted test job passed; the hosted summary job was not started because of the account's billing. The handoff lists each fact removed. No CIR needed.
<!-- SECTION:FINAL_SUMMARY:END -->
