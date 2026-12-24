---
id: RV-399
title: >-
  [INS-043] A project can pin the framework and keep its workflow in the
  repository
status: In Progress
assignee:
  - '@rv399'
created_date: '2026-12-24T15:19:48Z'
updated_date: '2026-12-24T20:20:34Z'
field_updated_at:
  content: '2026-12-24T20:20:34.064Z'
  status: '2026-12-24T20:20:34.064Z'
  assignee: '2026-12-24T20:20:34.064Z'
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
- [ ] #1 `framework pin` and `framework commit` each switch an existing project in one commit, with the refusals and the undo of `workflow external`; the first pin then commit gives back the same tree, source_commit included
- [ ] #2 An interrupted switch is detected, and the message says how to finish or undo it
- [ ] #3 `framework commit` works offline from the unpacked files
- [ ] #4 `check` reports a tracked framework file and a missing or changed .ravdo/.gitignore
- [ ] #5 `workflow external` works in a fresh clone of a pinned project, and `workflow internal` keeps the pin
- [ ] #6 Checking out, or bisecting across, the pin commit and older framework versions never stops, `git add -A` never picks up leftover framework files, and the guide lists how to clear leftovers
- [ ] #7 An upgrade on a committed branch commits every new framework file
- [ ] #8 A merge conflict in pin.json is named as one, and a read-only checkout that is already unpacked runs
- [ ] #9 A live sandboxed Claude worker and a live Codex worker read .ravdo/docs/ in their worktrees
- [ ] #10 The guide covers the points under Scope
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
Launched rv399: provider claude, model opus, effort high.
<!-- SECTION:NOTES:END -->
