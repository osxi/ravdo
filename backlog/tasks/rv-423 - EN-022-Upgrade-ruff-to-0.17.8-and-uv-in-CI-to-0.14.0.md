---
id: RV-423
title: '[EN-022] Upgrade ruff to 0.17.8 and uv in CI to 0.14.0'
status: Done
assignee:
  - '@claude'
created_date: '2026-12-27T23:56:39Z'
updated_date: '2026-12-28T17:17:05Z'
field_updated_at:
  status: '2026-12-28T16:49:40.323Z'
  assignee: '2026-12-28T15:24:26.924Z'
  content: '2026-12-28T17:17:05.688Z'
labels:
  - P3
  - size-S
  - lane-core
milestone: m-11
dependencies: []
priority: low
type: chore
ordinal: 420000
workflow_history:
  - at: '2026-12-27T23:56:39Z'
    status: To Do
  - at: '2026-12-28T15:24:26Z'
    from: To Do
    status: In Progress
  - at: '2026-12-28T16:49:40Z'
    from: In Progress
    status: Done
    checked: {ac: [1, 2, 3], dod: [1, 2, 3, 4, 5]}
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
ravdo's own lint and format run ruff 0.17.8, and CI installs uv 0.14.0.

## Why (user value)
Contributors get current fixes. The pins are ruff 0.14.3 and uv 0.13.10. A trial on 2026-12-27 with ruff 0.17.8 passed lint without a change; the formatter would change 2 files.

## Scope
Move the four ruff pins in `ravdo.toml` and the uv pin in `.github/workflows/ci.yml`. Commit the reformatted files on their own. `test_every_command_pins_the_same_ruff` compares `setup`, `format` and `lint` but not `format_check`: add it. Read the breaking changes of uv 0.14.0; one is that it uses the system certificates on macOS and Windows.

## Out of scope
A `pyproject.toml` with a lockfile: ruff is the only Python development tool, so `uvx` stays (2026-12-27). gdtoolkit, which the Godot preset runs in other projects.

## Verification
First show that the test fails when only `format_check` has another version. Then `check --full`, and `setup` followed by an offline `lint` in a new worktree, as a sandboxed worker runs it.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 setup, format, format_check and lint pin ruff 0.17.8, and CI installs uv 0.14.0
- [x] #2 A test fails when any one of the four ruff pins differs, format_check included
- [x] #3 Lint and the format check pass offline in a new worktree after setup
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
RED: with only format_check on another version the new test failed and the old one passed. After setup in a new worktree, lint and the format check passed with the network denied. ruff 0.17.8 also formats Python in Markdown, so two docs changed; one example now names its class so its methods stay indented. None of uv 0.14.0's breaking changes touches this use. Hosted CI: Ubuntu passed on 3.11 and 3.14; the macOS job got no runner (GitHub capacity) and is being retried. The human chose Done now, 2026-12-28.

Hosted macOS CI passed on 1e81eda, which holds this change.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
setup, format, format_check and lint pin ruff 0.17.8, held equal by a test that now covers format_check, and CI installs uv 0.14.0. Done by the coordinator, so there was no handoff to read. check --full passed on the merged result, on macOS with uv 0.14.0. Development tooling only; users see nothing. No CIR needed.
<!-- SECTION:FINAL_SUMMARY:END -->
