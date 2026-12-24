---
id: RV-388
title: '[PRC-167] worker launch enforces the worker limits'
status: In Progress
assignee:
  - '@rv388'
created_date: '2026-12-24T03:15:25Z'
updated_date: '2026-12-24T04:16:12Z'
field_updated_at:
  content: '2026-12-24T04:16:12.492Z'
  status: '2026-12-24T04:16:12.492Z'
  assignee: '2026-12-24T04:16:12.492Z'
labels:
  - P2
  - size-S
  - lane-process
milestone: m-4
dependencies: []
priority: medium
type: feature
ordinal: 385000
workflow_history:
  - at: '2026-12-24T03:15:25Z'
    status: To Do
  - at: '2026-12-24T04:16:12Z'
    from: To Do
    status: In Progress
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
A launch above the configured number of workers is refused.

## Why (user value)
Why: user. In `framework/lib/ravdo`, `max_workers` and `max_codex` appear only as defaults in `config.py`, though `delegation.md` states them as limits. `codex_starts_per_hour` is enforced. RV-70 already described `max_codex` as a cap on concurrency. Confirmed on main at c2bddfe on 2026-12-23 by reading the code.

## Scope
`worker launch`, before a worktree is created. `delegation.md` calls `max_codex` a limit, which is true only after this slice: make its text match. If CORE-103 also changes `worker.py`, run the two one after the other.

## Out of scope
Queueing a refused launch.

## Verification
Failing test first; the relevant full suites; `check --full` at the merge.

## Decisions
RV-70 and RV-136 for the Codex start cap.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 A launch above policy.max_workers or policy.max_codex is refused before a worktree is created, naming the live workers
- [ ] #2 A finished, closed or crashed worker does not hold a slot forever
- [ ] #3 resume of an existing worker is not counted twice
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
Batch 16 approved by the human 2026-12-23: provider claude, model sonnet, effort high, wave 2.

RV-387 runs beside this slice and reads launch records in resume.py: this slice owns the liveness helper; do not edit resume.py. When liveness cannot be determined, say so in the refusal and name the command that frees the slot.

Launched rv388: provider claude, model sonnet, effort high.
<!-- SECTION:NOTES:END -->
