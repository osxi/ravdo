---
id: RV-402
title: '[EN-017] The full suite needs much less CPU time, with the same tests'
status: To Do
assignee: []
created_date: '2026-12-24T18:03:58Z'
updated_date: '2026-12-24T18:03:59Z'
field_updated_at:
  content: '2026-12-24T18:03:59.701Z'
labels:
  - P1
  - size-M
  - lane-core
milestone: m-3
dependencies: []
priority: high
type: chore
ordinal: 399000
workflow_history:
  - at: '2026-12-24T18:03:58Z'
    status: To Do
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Why: user. Every slice waits for `check --full`: 351 s of a 360 s limit on 2026-12-24. A profile that day: 103 modules, 1834 tests, about 1290 s of CPU time, so four CPUs cannot finish it much under 322 s and more parallelism does not help. Every ravdo command starts slowly for users too.

Levers, in order: (1) load the command modules only when a command uses them; a prototype cut four modules from 135 to 105 s of CPU and `ravdo version` from 237 to 134 ms; (2) test projects that copy the framework compile it again on their first run; (3) 80 conformance suite tests take 28 percent of all test time and start a process for each step; (4) modules start by file size, not by how long they take.

Out of scope: choosing tests by what changed, dropping or weakening a test, moving a test to another tier, raising a limit.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 check --full passes in at most 240 s on the machine that took 351 s, or the handoff shows with measurements what still stands in the way
- [ ] #2 Every test that ran before still runs in the same tier, and no assertion is removed or weakened; the handoff compares the lists of tests
- [ ] #3 CPU time of the suite and the start time of version, ready and check are given before and after
- [ ] #4 An error in a module that is loaded late is still reported clearly, and check fails when any command module cannot be imported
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
Approved (human, 2026-12-24): claude opus medium, right after RV-398 and before RV-399.
<!-- SECTION:NOTES:END -->
