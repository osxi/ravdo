---
id: RV-404
title: '[CORE-111] worker launch can claim a task on the flat-files and sqlite boards'
status: Done
assignee:
  - '@rv404'
created_date: '2026-12-25T18:19:34Z'
updated_date: '2026-12-26T01:58:08Z'
field_updated_at:
  status: '2026-12-26T01:58:08.703Z'
  assignee: '2026-12-26T00:41:50.660Z'
  content: '2026-12-26T01:58:08.703Z'
labels:
  - P2
  - size-S
  - lane-core
milestone: m-11
dependencies: []
priority: medium
type: bug
ordinal: 401000
workflow_history:
  - at: '2026-12-25T18:19:34Z'
    status: To Do
  - at: '2026-12-26T00:41:50Z'
    from: To Do
    status: In Progress
  - at: '2026-12-26T01:58:08Z'
    from: In Progress
    status: Done
    checked: {ac: [1, 2, 3], dod: [1, 2, 3, 4, 5]}
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Why: user. Found on 2026-12-24 in throwaway projects. On both bundled boards every successful launch prints `could not claim AB-3: the board gave no task file path for AB-3`, so the task stays To Do and `ready` offers it again. Two causes in `worker.py`: the claim needs the optional `path` from `get`, which neither board returns, and it then calls the backend's CLI (`task edit`), which neither board has. The line printed for doing it by hand is the same `backlog task edit` command and fails with `board backend flat-files has no CLI passthrough`. `update-status` does work on both boards, but takes no assignee.

Related: both boards leave `paths` out of `capabilities`, so `worker finish` falls back to `backlog` and runs a second full check after a board commit. `path` and `paths` are optional in the protocol, so a project's own board can have the same gap: launch should then print a line that works there too.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 On a flat-files and on a sqlite project, a successful `worker launch` leaves the task In Progress with the worker named, in one commit that holds only board files
- [x] #2 When a claim fails, the line that launch prints works on the selected board
- [x] #3 A board commit made on main during `worker finish` leads to the quick steps only on both boards, as on backlog-md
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
2026-12-25 coordinator: approved by the human in batch 18. Claude opus medium. Any protocol addition is optional: boards without it (a project's own, backlog-md, cli-bridge) behave as before. Cover the claim after worker resume as well as launch. The by-hand line must work on a board with neither a CLI passthrough nor a path. The claim commit holds board files only, so no lock, journal or WAL file of sqlite. Extend the conformance suite and the plugin docs.

Launched rv404: provider claude, model opus, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Merged in 0f3e064. On the flat-files and sqlite boards, worker launch and resume set the task In Progress with the worker's name in its notes, in one commit of the board file. The line printed after a failed claim fits the selected board. A board commit during worker finish costs the quick steps only. A project's own board can add the optional claim verb.

Checked: check --full on the merged result; live on both boards in throwaway projects with real headless Claude workers: the claim commit, the printed line run as pasted after a forced failure, and a claim committed during a real finish. Not tried live: worker resume, and Herdr with these boards (tests cover both).

For a board that is neither backlog-md nor lists claim, the printed line is now board update-status, which works everywhere but records no assignee; launch says so. Reachable: yes, at the first launch on either board, from the next release. CDR candidate dismissed: an optional verb is what protocol 1 allows, and plugins.md documents it. No CIR needed. Follow-up: CORE-112.
<!-- SECTION:FINAL_SUMMARY:END -->
