---
id: RV-377
title: '[PRC-165] worker finish works in a project without a format command'
status: Done
assignee:
  - '@rv377'
created_date: '2026-12-24T03:15:15Z'
updated_date: '2026-12-24T03:50:05Z'
field_updated_at:
  status: '2026-12-24T03:50:05.914Z'
  assignee: '2026-12-24T03:26:57.591Z'
  content: '2026-12-24T03:50:05.914Z'
labels:
  - P1
  - size-S
  - lane-process
milestone: m-4
dependencies: []
priority: high
type: bug
ordinal: 374000
workflow_history:
  - at: '2026-12-24T03:15:15Z'
    status: To Do
  - at: '2026-12-24T03:26:57Z'
    from: To Do
    status: In Progress
  - at: '2026-12-24T03:50:05Z'
    from: In Progress
    status: Done
    checked: {ac: [1, 2, 3], dod: [1, 2, 3, 4, 5]}
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
`worker finish` completes in a project whose `[commands] format` is empty.

## Why (user value)
Why: user. The generic preset leaves `format` empty. There `worker finish` merges the branch, prints `no 'format' command in ravdo.toml [commands]`, then `format failed; nothing after this step ran`. A second run stops at the same place, so the slice stays merged, unchecked and never closed out. Reproduced on main at c2bddfe on 2026-12-23 with a synthetic project.

## Scope
`finish` in `framework/lib/ravdo/worker_finish.py`: it treats the exit 2 of `check.passthrough` for an empty command as a failure, while `check` itself skips empty commands.

Reproduce: a generic project with only `test` set and a worktree on `feat/<prefix>-1-x` holding one commit; run `worker finish <PREFIX>-1` twice.

## Out of scope
How a preset wrapper reports a tool that is not configured (CORE-101).

## Verification
Failing test first; the relevant full suites; `check --full` at the merge.

## Decisions
None apply.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 With format empty, finish says that format is not configured, runs check --full and completes
- [x] #2 A configured format command that fails still stops finish
- [x] #3 A project already stuck in this state completes when finish runs again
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
Batch 16 approved by the human 2026-12-23: provider claude, model sonnet, effort medium, wave 1.

Launched rv377: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Shipped: worker finish says that format is not configured and goes on to check --full; a configured formatter that fails still stops it, whatever its exit code. Merge 8355ff1. Checked: check --full green at the merge; the worker finished a synthetic generic project with the real command. Not verified: a real project that was already stuck (covered by a test). No CIR needed. Reachable: worker finish in a project with an empty format.
<!-- SECTION:FINAL_SUMMARY:END -->
