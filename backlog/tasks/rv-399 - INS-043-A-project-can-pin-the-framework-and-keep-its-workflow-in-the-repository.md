---
id: RV-399
title: >-
  [INS-043] A project can pin the framework and keep its workflow in the
  repository
status: Done
assignee:
  - '@rv399'
created_date: '2026-12-24T15:19:48Z'
updated_date: '2026-12-24T21:15:17Z'
field_updated_at:
  status: '2026-12-24T21:15:17.610Z'
  assignee: '2026-12-24T20:20:34.064Z'
  content: '2026-12-24T21:15:17.610Z'
labels:
  - P1
  - size-L
  - lane-install
milestone: m-3
dependencies:
  - RV-395
  - RV-396
  - RV-402
priority: high
type: feature
ordinal: 396000
workflow_history:
  - at: '2026-12-24T15:19:48Z'
    status: To Do
  - at: '2026-12-24T20:20:34Z'
    from: To Do
    status: In Progress
  - at: '2026-12-24T21:15:17Z'
    from: In Progress
    status: Done
    checked: {ac: [1, 2, 3, 4, 5, 6, 7, 8, 9, 10], dod: [1, 2, 3, 4, 5]}
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
`ravdo framework pin` and `ravdo framework commit` switch any project between a pinned and a committed framework.

## Why (user value)
Why: user. The committed framework is most of what ravdo adds to a repository: 182 of 197 files in a new install.

## Scope
The two commands, `check`, `workflow external` and `internal`, `upgrade`, and the guide: what a pin costs, how CI and an offline machine fill the cache, that history stays, how to clear leftovers after checking out an older commit, and that scripts run a ravdo command before they call a path in `.ravdo/`.

## Out of scope
The default for new installs (INS-044).

## Decisions
ADR-0011, ADR-0009, CDR-0046.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 `framework pin` and `framework commit` each switch an existing project in one commit, with the refusals and the undo of `workflow external`; the first pin then commit gives back the same tree, source_commit included
- [x] #2 An interrupted switch is detected, and the message says how to finish or undo it
- [x] #3 `framework commit` works offline from the unpacked files
- [x] #4 `check` reports a tracked framework file and a missing or changed .ravdo/.gitignore
- [x] #5 `workflow external` works in a fresh clone of a pinned project, and `workflow internal` keeps the pin
- [x] #6 Checking out, or bisecting across, the pin commit and older framework versions never stops, `git add -A` never picks up leftover framework files, and the guide lists how to clear leftovers
- [x] #7 An upgrade on a committed branch commits every new framework file
- [x] #8 A merge conflict in pin.json is named as one, and a read-only checkout that is already unpacked runs
- [x] #9 A live sandboxed Claude worker and a live Codex worker read .ravdo/docs/ in their worktrees
- [x] #10 The guide covers the points under Scope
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
Launched rv399: provider claude, model opus, effort high.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
ravdo framework pin and framework commit switch a project in one commit; with a pin git tracks 3 files in .ravdo/. Checked by the coordinator on a copy of ravdo-volleyball: 187 tracked files became 3 (30241 lines), a fresh clone ran, an old commit and back stayed clean, and framework commit without a reachable source gave back the same tree. A live sandboxed Claude worker and a live Codex worker, both without Herdr, read .ravdo/docs/ in their worktrees. check --full green at the merge (tests 322 s of 360). Not verified yet: macOS, and a pin fetched from a published release. Decisions: CDR-0054, CDR-0055. No CIR. The default for new installs is RV-400.
<!-- SECTION:FINAL_SUMMARY:END -->
