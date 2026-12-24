---
id: RV-402
title: '[EN-017] The full suite needs much less CPU time, with no less coverage'
status: In Progress
assignee:
  - '@rv402'
created_date: '2026-12-24T18:03:58Z'
updated_date: '2026-12-24T18:37:03Z'
field_updated_at:
  labels: '2026-12-24T18:06:13.255Z'
  content: '2026-12-24T18:37:03.555Z'
  status: '2026-12-24T18:37:03.555Z'
  assignee: '2026-12-24T18:37:03.555Z'
labels:
  - P1
  - size-L
  - lane-core
milestone: m-3
dependencies: []
priority: high
type: chore
ordinal: 399000
workflow_history:
  - at: '2026-12-24T18:03:58Z'
    status: To Do
  - at: '2026-12-24T18:37:03Z'
    from: To Do
    status: In Progress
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
- [ ] #2 CPU time of the suite and the start time of version, ready and check are given before and after
- [ ] #3 An error in a module that is loaded late is still reported clearly, and check fails when any command module cannot be imported
- [ ] #4 A coverage baseline (lines and branches, child processes included) is measured before any test changes; one documented command repeats it, and the result per module is in the handoff
- [ ] #5 Coverage of lines and branches is not lower afterwards, in total and for each framework module
- [ ] #6 Each test, fixture or example that is removed or merged is listed with the test that still covers it; for each such group a bug put into the code on purpose is still caught
- [ ] #7 A stub replaces only what surrounds the code under test (git hosts, npx, agents, clocks); at least one real end-to-end test stays for each command and for each plugin profile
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

Extended by the human (2026-12-24): duplicate tests and examples may be removed or merged, and slow surroundings may be stubbed, never the code under test, with a coverage baseline first. This replaces 'dropping a test' under Out of scope; weakening one, moving it to another tier and raising a limit stay out.

Launched rv402: provider claude, model opus, effort medium.
<!-- SECTION:NOTES:END -->
