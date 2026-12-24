---
id: RV-400
title: '[INS-044] New installs pin the framework'
status: In Progress
assignee:
  - '@rv400'
created_date: '2026-12-24T15:19:49Z'
updated_date: '2026-12-24T22:48:59Z'
field_updated_at:
  status: '2026-12-24T22:03:24.754Z'
  assignee: '2026-12-24T22:03:24.754Z'
  content: '2026-12-24T22:48:59.130Z'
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
  - at: '2026-12-24T22:48:59Z'
    checked: {ac: [1]}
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
- [x] #1 The gate above is met and its results are in the task notes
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

Gate, hosted CI (2026-12-24): a project pinned to the public v0.6.0 passed doctor --offline and check on ubuntu-latest and macos-latest with an empty cache, and git status stayed clean (osxi/ravdo-pin-gate, run 51678578617). The cloud agent sandbox is still open. Handoff read, 2 commits at 3fbaaf0; the coordinator tried the default install, a second clone, --framework committed, an existing project with uncommitted edits, no source with an empty cache (refused, nothing written) and with a filled one. Merge held by the human until ravdo-volleyball has used the pin for about a week, and close to the release, because README and guide then name the new version.

Gate, cloud agent sandbox (2026-12-24): passed in one Claude cloud session. The first command fetched v0.6.0 from GitHub, doctor was clean, check passed, .ravdo/docs/ was readable and git status stayed clean. doctor names bwrap and socat as missing there, so worker launch refuses Claude workers in it unless they are installed. With this the gate is met; only the human's trial week holds the merge.
<!-- SECTION:NOTES:END -->
