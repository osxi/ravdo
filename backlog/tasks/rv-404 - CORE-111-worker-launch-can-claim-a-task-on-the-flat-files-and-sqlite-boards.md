---
id: RV-404
title: '[CORE-111] worker launch can claim a task on the flat-files and sqlite boards'
status: In Progress
assignee:
  - '@rv404'
created_date: '2026-12-25T18:19:34Z'
updated_date: '2026-12-26T00:41:50Z'
field_updated_at:
  content: '2026-12-26T00:41:50.660Z'
  status: '2026-12-26T00:41:50.660Z'
  assignee: '2026-12-26T00:41:50.660Z'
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
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Why: user. Found on 2026-12-24 in throwaway projects. On both bundled boards every successful launch prints `could not claim AB-3: the board gave no task file path for AB-3`, so the task stays To Do and `ready` offers it again. Two causes in `worker.py`: the claim needs the optional `path` from `get`, which neither board returns, and it then calls the backend's CLI (`task edit`), which neither board has. The line printed for doing it by hand is the same `backlog task edit` command and fails with `board backend flat-files has no CLI passthrough`. `update-status` does work on both boards, but takes no assignee.

Related: both boards leave `paths` out of `capabilities`, so `worker finish` falls back to `backlog` and runs a second full check after a board commit. `path` and `paths` are optional in the protocol, so a project's own board can have the same gap: launch should then print a line that works there too.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 On a flat-files and on a sqlite project, a successful `worker launch` leaves the task In Progress with the worker named, in one commit that holds only board files
- [ ] #2 When a claim fails, the line that launch prints works on the selected board
- [ ] #3 A board commit made on main during `worker finish` leads to the quick steps only on both boards, as on backlog-md
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read; Final Summary written (CIR linked if one was needed)
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks only for user impact or the security boundary; other edge cases are Known limitations lines
<!-- DOD:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
2026-12-25 coordinator: approved by the human in batch 18. Claude opus medium. Any protocol addition is optional: boards without it (a project's own, backlog-md, cli-bridge) behave as before. Cover the claim after worker resume as well as launch. The by-hand line must work on a board with neither a CLI passthrough nor a path. The claim commit holds board files only, so no lock, journal or WAL file of sqlite. Extend the conformance suite and the plugin docs.

Launched rv404: provider claude, model opus, effort medium.
<!-- SECTION:NOTES:END -->
