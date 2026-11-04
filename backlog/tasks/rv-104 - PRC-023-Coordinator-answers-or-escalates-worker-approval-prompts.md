---
id: RV-104
title: '[PRC-023] Coordinator answers or escalates worker approval prompts'
status: Done
assignee:
  - '@rv104'
created_date: '2026-11-01 18:43'
updated_date: '2026-11-04 22:28'
labels:
  - P1
  - size-M
  - lane-process
milestone: m-3
dependencies:
  - RV-64
priority: high
type: feature
ordinal: 102000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
A worker parked on a tool approval prompt (BLOCKED) is read, classified and either answered by the coordinator or escalated with the exact question, without the human having to find the pane.

## Why (user value)
On 2026-11-01 a Codex worker (RV-94) sat on an approval prompt for an env-prefixed local command until the human answered it; a worker idle on a prompt costs wall time and the human has to hunt for it. The human ruled on 2026-11-01 that the coordinator answers and fixes stuck workers.

## Scope
1. `ravdo worker approve <agent> [--once|--always|--deny]` (and a coordinator-side helper the monitor can call): read the pane via the launcher seam (RV-64), parse the prompt (command, reason, options) and print it.
2. Policy in ravdo.toml (`[worker.approvals]`): allow patterns (local, read-only, inside the worktree, the .ravdo/ravdo wrapper, env-prefixed ravdo commands, git add/commit/status/diff) answer yes-once automatically; deny patterns (push, remote, fetch, pull, clone, gh, network installs, anything outside the worktree, destructive deletes) answer no and tell the worker what to do differently; everything else escalates to the human with the command text.
3. The BLOCKED monitor event carries the parsed command and the policy verdict.
4. Document the rule in delegation.md next to the Codex rules, covering Claude and Codex prompt shapes.
5. Fold in the RV-95 trust-prompt case and the RV-69 env-prefix case as policy entries.

## Out of scope
Changing what workers are allowed to do (the rules files stay as they are); remote answering outside Herdr.

## Verification
Fixture panes for each prompt shape: allowed command answered once, denied command refused with guidance, unknown command escalated; nothing is ever answered "always" without the config saying so.

## Decisions
Human 2026-11-01: coordinator answers worker approval prompts. Related: RV-95, RV-69, RV-64, RV-65.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 worker approve prints the parsed prompt and applies the configured allow, deny or escalate verdict
- [x] #2 The BLOCKED monitor event includes the command and the verdict
- [x] #3 Allow and deny patterns are config-driven; push, remote, gh and network installs are denied by default
- [x] #4 Fixture tests cover Claude and Codex prompt shapes, including the env-prefixed command case
- [x] #5 delegation.md documents the rule
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 check --full is green
- [x] #2 Privacy scan is clean
- [x] #3 Worker handoff read and CIR linked in Final Summary
- [x] #4 Docs updated if behavior changed
- [x] #5 Follow-ups filed as tasks
<!-- DOD:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Worker slice. worker approve reads the pane through new optional launcher verbs read/answer (Herdr implements both), applies [worker.approvals] allow/deny (defaults in approvals.py; always and auto default off), escalates the rest with exit 3. BLOCKED carries command and verdict. Docs: worker-approvals.md, delegation.md. Key presses are verified against fixture panes only. See reports/rv-104-handoff.md.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
CIR-0035. Merged with check --full green.
<!-- SECTION:FINAL_SUMMARY:END -->
