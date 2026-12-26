---
id: RV-406
title: >-
  [CORE-112] The other printed board commands work on the flat-files and sqlite
  boards
status: Done
assignee:
  - '@rv406'
created_date: '2026-12-26T01:58:06Z'
updated_date: '2026-12-26T15:50:29Z'
field_updated_at:
  status: '2026-12-26T15:50:29.206Z'
  assignee: '2026-12-26T15:02:27.303Z'
  labels: '2026-12-26T15:50:27.345Z'
  content: '2026-12-26T15:50:27.345Z'
labels:
  - P2
  - size-S
  - lane-core
  - review-debt
milestone: m-11
dependencies: []
priority: medium
type: bug
ordinal: 403000
workflow_history:
  - at: '2026-12-26T01:58:06Z'
    status: To Do
  - at: '2026-12-26T15:02:27Z'
    from: To Do
    status: In Progress
  - at: '2026-12-26T15:50:17Z'
    checked: {ac: [1, 2], dod: [1, 2, 3, 4, 5]}
  - at: '2026-12-26T15:50:29Z'
    from: In Progress
    status: Done
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-404.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 on both boards every command that `ravdo resume` prints for an unclaimed or merged task runs without error
- [x] #2 with a separate workflow repository `worker finish` notes the code commit on the task on both boards
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 check --full is green
- [x] #2 Privacy scan is clean
- [x] #3 Worker handoff read; Final Summary written (CIR linked if one was needed)
- [x] #4 Docs updated if behavior changed
- [x] #5 Follow-ups filed as tasks only for user impact or the security boundary; other edge cases are Known limitations lines
<!-- DOD:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Approved by the human on 2026-12-26 for the next session, with a Claude worker, so it can be in v0.7.0.

Batch 19: claude opus medium. The commands that fail today: owed.py prints `backlog task edit <ID> -s ... -a ...` (unclaimed) and `backlog task edit <ID> -s Done` (merged) for every board; worker_finish.note_commit calls the board's passthrough with `task edit --append-notes`. RV-404 added the optional `claim` verb and worker.by_hand, which prints the right line per board (CDR-0057).

Launched rv406: provider claude, model opus, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
On flat-files and sqlite every command that ravdo resume prints for an unclaimed or merged task runs as printed, and commits the board so that worker finish can follow. With a separate workflow repository finish and close note the code commit there through a new optional board verb, note. Merge 7a6b5a6; check --full green at the merge. Not verified: the real Backlog.md CLI on the note path (unchanged, tested with the fake CLI). CDR-0058 (the note verb) is proposed: the human decides, hence review-debt. No CIR, no follow-ups.
<!-- SECTION:FINAL_SUMMARY:END -->
