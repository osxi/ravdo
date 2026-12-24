---
id: RV-400
title: '[INS-044] New installs pin the framework'
status: In Progress
assignee:
  - '@rv400'
created_date: '2026-12-24T15:19:49Z'
updated_date: '2026-12-24T22:03:24Z'
field_updated_at:
  status: '2026-12-24T22:03:24.754Z'
  assignee: '2026-12-24T22:03:24.754Z'
  content: '2026-12-24T22:03:24.755Z'
labels:
  - P2
  - size-M
  - lane-install
milestone: m-3
dependencies:
  - RV-399
priority: medium
type: feature
ordinal: 397000
workflow_history:
  - at: '2026-12-24T15:19:49Z'
    status: To Do
  - at: '2026-12-24T22:03:24Z'
    from: To Do
    status: In Progress
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
`ravdo init` tracks 3 files in `.ravdo/` unless the user asks for a committed framework.

## Why (user value)
Why: user. A new project then tracks about 18 ravdo files instead of 197.

## Gate
Before the default changes, `check` passes in a pinned project on hosted CI (Linux and macOS) and in a cloud agent sandbox.

## Notes
The suite blocks fetching on purpose, so the shared test fixtures use `--framework committed`, except those about the pin. Entry docs stay inside their word budget.

## Decisions
ADR-0011.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 The gate above is met and its results are in the task notes
- [ ] #2 `init` tracks 3 files in .ravdo/; `--framework committed` gives the install of today
- [ ] #3 `init` uses the cache when it has the release; when neither cache nor source has it, `init` refuses and names --framework committed
- [ ] #4 `init` writes .ravdo-plugins/README.md only when the project has a plugin
- [ ] #5 AGENTS.md and CLAUDE.md tell an agent to run `.ravdo/ravdo doctor` before it opens a file in .ravdo/
- [ ] #6 Before the release a new install, an upgrade and a second clone are tested from the public tag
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
Launched rv400: provider claude, model opus, effort medium.
<!-- SECTION:NOTES:END -->
