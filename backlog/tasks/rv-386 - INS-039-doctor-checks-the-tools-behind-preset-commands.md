---
id: RV-386
title: '[INS-039] doctor checks the tools behind preset commands'
status: In Progress
assignee:
  - '@rv386'
created_date: '2026-12-24T03:15:23Z'
updated_date: '2026-12-24T14:23:23Z'
field_updated_at:
  content: '2026-12-24T14:23:23.287Z'
  status: '2026-12-24T14:23:23.287Z'
  assignee: '2026-12-24T14:23:23.287Z'
labels:
  - P2
  - size-M
  - lane-install
milestone: m-3
dependencies:
  - RV-378
  - RV-379
priority: medium
type: feature
ordinal: 383000
workflow_history:
  - at: '2026-12-24T03:15:23Z'
    status: To Do
  - at: '2026-12-24T14:23:23Z'
    from: To Do
    status: In Progress
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
`doctor` names the real tool behind lint, format and test, and says whether it runs.

## Why (user value)
Why: user. For a preset, `doctor` prints `ok commands.lint: sh`: it finds the shell, not the tool. In a small Python project it ended with `doctor: clean`, and then both `setup` and `check` failed. The causes were local (a version-manager shim for ruff with no version set, and no virtual environment), but doctor exists to name such causes, as it already does for `npx` (RV-356). Confirmed on main at c2bddfe on 2026-12-23 by reading the code.

## Scope
The bundled presets' wrappers and `framework/lib/ravdo/doctor.py`. Use the "not configured" signal from CORE-101.

## Out of scope
Installing or repairing a tool.

## Verification
Failing test first; the relevant full suites; `check --full` at the merge.

## Decisions
None apply.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 For each bundled preset, doctor names the real tool behind lint, format and test, and says ok, missing, does not run, or not configured
- [ ] #2 A shim that is on PATH but does not run is reported with its first error line
- [ ] #3 Python without an active environment, where setup will refuse, is reported with the fix
- [ ] #4 The probe installs nothing, changes no file and uses no network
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
Approved (human, 2026-12-24): claude opus medium. Decided: a preset tool that is missing or does not run is a doctor problem and exits 1; a command that is not configured stays informational.

Launched rv386: provider claude, model opus, effort medium.
<!-- SECTION:NOTES:END -->
