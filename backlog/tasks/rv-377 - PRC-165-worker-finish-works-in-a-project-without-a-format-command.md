---
id: RV-377
title: '[PRC-165] worker finish works in a project without a format command'
status: In Progress
assignee:
  - '@rv377'
created_date: '2026-12-24T03:15:15Z'
updated_date: '2026-12-24T03:26:57Z'
field_updated_at:
  content: '2026-12-24T03:26:57.591Z'
  status: '2026-12-24T03:26:57.591Z'
  assignee: '2026-12-24T03:26:57.591Z'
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
- [ ] #1 With format empty, finish says that format is not configured, runs check --full and completes
- [ ] #2 A configured format command that fails still stops finish
- [ ] #3 A project already stuck in this state completes when finish runs again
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
Batch 16 approved by the human 2026-12-23: provider claude, model sonnet, effort medium, wave 1.

Launched rv377: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->
