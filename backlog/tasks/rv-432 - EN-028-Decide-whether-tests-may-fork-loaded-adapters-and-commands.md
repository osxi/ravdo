---
id: RV-432
title: '[EN-028] Decide whether tests may fork loaded adapters and commands'
status: To Do
assignee: []
created_date: '2026-12-29T16:01:20Z'
updated_date: '2026-12-29T16:06:39Z'
field_updated_at:
  content: '2026-12-29T16:06:39.951Z'
labels:
  - P2
  - size-M
  - lane-core
milestone: m-1
dependencies:
  - RV-430
priority: medium
type: spike
ordinal: 429000
workflow_history:
  - at: '2026-12-29T16:01:21Z'
    status: To Do
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
A go or no-go, with numbers, on starting bundled Python adapters, repository `ravdo` commands and the test modules themselves from a loaded process in tests.

## Why
Most of the fast tier is many small starts, and no other task cuts them. Upper bounds, not savings: test processes start bundled adapters 444 times in the fast tier (40 CPU s) and 1,223 times in the full one (127 CPU s), and starting, importing and cleaning up the 124 test modules takes 44 CPU s in the fast tier.

## Evidence
`ready`, `doctor --offline` and `check` gave the same output and exit code when forked; `ready` took 12 ms in place of 104. A prototype that forks bundled adapters took test_flat_files from 3.2 to 1.9 CPU s and test_telemetry_store from 3.0 to 2.0, both passing. Eight small test modules took 36 CPU ms each when forked from a loaded process, 151 when started. The adapter prototype forked straight from the test process, which would let a patch made by a test leak into the adapter.

## Questions to answer
- Can a clean server, loaded before any test and forked from, keep patches, environment, working directory, sessions, signals and time limits as with a real start?
- What stays real: conformance suites and at least one path per adapter (ADR-0007), installed copies and pinned frameworks (733 of 1,099 `ravdo` runs use one; a loaded repository framework would test the wrong code there), sandbox and signal tests.
- What does each of the three save, and which of them is worth its risk?

## Threshold
Decide each of the three on its own. Go if the modules it applies to, named before measuring, use at least 25% less CPU in the median of five one-job runs on an idle machine, and every isolation question is answered by a test. Otherwise no-go. Process counts do not help here: a fork counts as a process. Either way write a proposed record; the implementation is a separate task that the human approves.

## Records
ADR-0007, CDR-0053, CDR-0044.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 A proposed decision record answers each question and states go or no-go against the threshold for each of the three, with five runs before and after
- [ ] #2 A test shows whether a patch, an environment change and a changed working directory in the test process reach the adapter
- [ ] #3 Nothing of the prototype is merged
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read; Final Summary written (CIR linked if one was needed)
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks only for user impact or the security boundary; other edge cases are Known limitations lines
<!-- DOD:END -->
