---
id: RV-422
title: '[PRE-062] The Godot preset runs gdtoolkit 4.8.0'
status: In Progress
assignee:
  - '@claude'
created_date: '2026-12-27T23:56:34Z'
updated_date: '2026-12-28T15:24:26Z'
field_updated_at:
  status: '2026-12-28T15:24:26.765Z'
  assignee: '2026-12-28T15:24:26.765Z'
labels:
  - P3
  - size-S
  - lane-presets
milestone: m-11
dependencies: []
decisions:
  - decision-cdr-19
priority: low
type: chore
ordinal: 419000
workflow_history:
  - at: '2026-12-27T23:56:34Z'
    status: To Do
  - at: '2026-12-28T15:24:26Z'
    from: To Do
    status: In Progress
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
The Godot preset runs gdtoolkit 4.8.0 when a project has none on PATH.

## Why (user value)
4.8.0 fixes a formatter crash, duplicated or moved comments and several parsing errors that Godot users can meet with the pinned 4.5.0.

## Scope
Move the default `GDTOOLKIT_SPEC` in `framework/presets/godot/godot-tool`, with the tests and `presets.md` that name it. Existing projects can see new results: the `unused-variable` check is new, `static func` now counts in three checks, `excluded_directories` also applies to files passed directly, and some files format differently. 4.8.0 needs Python 3.11 or newer. Say this in the changelog, with `GDTOOLKIT_SPEC=gdtoolkit==4.5.0` as the way to stay.

## Out of scope
GdUnit4, which is current (6.2.3). Changing which gdtoolkit wins: one on PATH still does.

## Verification
Tests first, with the new version. Then `lint`, `format` and the format check with the real 4.8.0 on a synthetic Godot 4 project, compared with 4.5.0.

## Decisions
CDR-0019 names 4.5.0 and says that the pin is bumped by hand.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Without gdtoolkit on PATH, lint, format and the format check run gdtoolkit 4.8.0 through uvx, and the install hint names it
- [ ] #2 The three commands were run with the real 4.8.0 on a synthetic Godot 4 project
- [ ] #3 The changelog says what can newly fail or format differently, that Python 3.11 is needed, and how to stay on 4.5.0
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read; Final Summary written (CIR linked if one was needed)
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks only for user impact or the security boundary; other edge cases are Known limitations lines
<!-- DOD:END -->
