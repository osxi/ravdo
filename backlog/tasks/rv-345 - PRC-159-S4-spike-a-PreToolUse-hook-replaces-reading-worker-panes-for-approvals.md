---
id: RV-345
title: >-
  [PRC-159] S4 spike: a PreToolUse hook replaces reading worker panes for
  approvals
status: Done
assignee:
  - '@rv345'
created_date: '2026-12-21T19:23:00Z'
updated_date: '2026-12-24T00:43:08Z'
field_updated_at:
  status: '2026-12-24T00:43:08.877Z'
  assignee: '2026-12-23T23:33:46.599Z'
  content: '2026-12-24T00:43:08.878Z'
labels:
  - P3
  - size-S
  - lane-process
milestone: m-11
dependencies:
  - RV-343
priority: low
type: spike
ordinal: 342000
workflow_history:
  - at: '2026-12-23T23:33:46Z'
    from: To Do
    status: In Progress
  - at: '2026-12-24T00:43:08Z'
    from: In Progress
    status: Done
    checked: {ac: [1], dod: [1, 2, 3, 4, 5]}
---

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 A decided and recorded answer: can a PreToolUse hook replace pane reading for Claude workers (and what Codex offers), with a prototype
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

Batch 15, 2026-12-23: runs before RV-344, since the answer may change what worker approve still has to do. A sandboxed worker has no network: test the prototype on synthetic hook input and list the exact live checks for the coordinator to run.

Launched rv345: provider claude, model sonnet, effort high.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Answer: no hook. Sandboxed and headless workers never prompt, and a hook could not answer escalations, folder-trust or update prompts, so worker approve keeps reading the pane (CDR-0044, accepted by the human). The prototype is in git history only (638bbcb), removed before the merge 99135e0. Checked: check --full green. Not verified: the hook in a live Claude session and what Codex offers; the decision does not depend on them. No CIR: CDR-0044 holds it. Nothing ships, so there is nothing for a user to reach.
<!-- SECTION:FINAL_SUMMARY:END -->
