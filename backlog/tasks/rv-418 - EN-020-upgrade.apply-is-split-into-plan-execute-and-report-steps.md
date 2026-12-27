---
id: RV-418
title: '[EN-020] upgrade.apply is split into plan, execute and report steps'
status: In Progress
assignee:
  - '@rv418'
created_date: '2026-12-27T01:39:47Z'
updated_date: '2026-12-27T15:56:55Z'
field_updated_at:
  content: '2026-12-27T15:56:55.916Z'
  status: '2026-12-27T15:56:55.916Z'
  assignee: '2026-12-27T15:56:55.916Z'
labels:
  - P2
  - size-M
  - lane-install
milestone: m-11
dependencies: []
references:
  - framework/lib/ravdo/upgrade.py
  - tests/test_upgrade.py
priority: medium
type: chore
ordinal: 415000
workflow_history:
  - at: '2026-12-27T01:39:47Z'
    status: To Do
  - at: '2026-12-27T15:56:55Z'
    from: To Do
    status: In Progress
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Why: contributor. The human asked for this task on 2026-12-26 after a code quality scan. apply in framework/lib/ravdo/upgrade.py is the most complex function in framework/: 122 lines, cyclomatic complexity 56 (radon), cognitive complexity 63 (complexipy). It mixes validation, the --check output, the upgrade itself, rollback and the final report, and a mistake in it could damage a user's repository. Scope: a refactor of apply into smaller functions with the same behavior; no change to messages, exit codes, the order of refusals or what is committed. Other complex functions are out of scope.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Planning and refusals, execution with its rollback, and reporting are separate functions, and apply only connects them
- [ ] #2 apply and each function split out of it have a cyclomatic complexity of at most 15 (ruff C901)
- [ ] #3 Messages, exit codes, the order of refusals and the upgrade commit are unchanged: the existing upgrade tests pass with no assertion changed
- [ ] #4 Tests cover --check, --sync-agents, a pinned project, a failed migration and an interrupted upgrade; any case missing today is added before the refactor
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
Approved by the human on 2026-12-27: provider claude, model opus, effort high. The full suite limit stays 420 s (last run 396 s): new tests must be cheap, and slow tests are sped up without losing coverage if a quiet run goes over.

Launched rv418: provider claude, model opus, effort high.
<!-- SECTION:NOTES:END -->
