---
id: RV-51
title: '[PRC-015] Automation audit and up-front open questions'
status: In Progress
assignee:
  - '@rv51'
created_date: '2026-10-31 00:54'
updated_date: '2026-11-12 02:44'
labels:
  - P1
  - size-M
  - lane-process
milestone: m-4
dependencies:
  - RV-49
priority: high
type: feature
ordinal: 51000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
Make 'automate everything except pushing to a remote; ask clarifications early' a checked part of the process, without slowing autonomous work.

## Why (user value)
The operator is asked once, at the moment they request the next work, and then waves run to completion without stopping.

## Scope
1. Audit every process step (integration, close-out, telemetry harvest, board updates, merges, cleanup, gates) and list which are still manual; automate each one or record why not. Pushing stays opt-in (policy.push_after_integrate).
2. Add an Open questions field to the task template. `ready` and the approval table surface unanswered questions in the same up-front confirmation as provider, model and effort.
3. Rule in delegation.md and the worker contract: questions are asked only at that up-front point, never during a running wave. A worker that hits a decision outside its scope records it under Deviations, picks the safest choice inside scope, and continues; it stops only for a human-owned decision that blocks all progress (BLOCKED event).
4. A task with unanswered open questions is not launched until the operator answers them or defers them explicitly.

## Out of scope
Changing push defaults; adding prompts inside a running wave.

## Verification
Tests that ready lists open questions and that the approval table includes them; docs test for the new rule.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Audit table in docs lists every process step as automated, to automate (with task id), or intentionally manual with a reason
- [ ] #2 Task template has Open questions; ready and the approval table show unanswered ones in the up-front confirmation
- [ ] #3 delegation.md and worker-contract.md state that no questions are asked during a running wave
- [ ] #4 Launch refuses a task with unanswered open questions until answered or deferred
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read and CIR linked in Final Summary
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks
<!-- DOD:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Audit input (RV-71): close-out (exit agent, harvest, remove worktree, close workspace) is automated by 'ravdo worker close <ID>'; branch deletion stays opt-in (--delete-branch).
<!-- SECTION:NOTES:END -->
