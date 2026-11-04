---
id: RV-98
title: '[CORE-062] check says which gates were skipped in its result line'
status: In Progress
assignee:
  - '@rv98'
created_date: '2026-11-01 15:56'
updated_date: '2026-11-04 22:19'
labels:
  - P2
  - size-S
  - lane-core
milestone: m-3
dependencies: []
priority: medium
type: feature
ordinal: 96000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Found in the RV-25 scratch run (2026-10-31).

On a fresh project check printed 'All checks passed.' while lint and test were skipped for lack of a command. The kickoff playbook says a missing gate must not be reported as green. The final line should say what did not run.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 The result line names skipped lint or test (e.g. passed, lint and test not configured)
- [ ] #2 The exact 'All checks passed.' line still appears only when every configured gate ran
- [ ] #3 AGENTS.md finishing text and the check tests match
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read and CIR linked in Final Summary
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks
<!-- DOD:END -->
