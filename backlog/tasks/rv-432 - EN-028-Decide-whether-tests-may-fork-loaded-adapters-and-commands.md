---
id: RV-432
title: '[EN-028] Decide whether tests may fork loaded adapters and commands'
status: Done
assignee:
  - '@rv432'
created_date: '2026-12-29T16:01:20Z'
updated_date: '2026-12-31T22:49:38Z'
field_updated_at:
  status: '2026-12-31T22:40:31.161Z'
  assignee: '2026-12-31T20:20:26.994Z'
  labels: '2026-12-31T22:49:38.751Z'
  content: '2026-12-31T22:49:38.751Z'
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
  - at: '2026-12-31T20:20:26Z'
    from: To Do
    status: In Progress
  - at: '2026-12-31T22:40:31Z'
    from: In Progress
    status: Done
    checked: {ac: [1, 2, 3], dod: [1, 2, 3, 4, 5]}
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
- [x] #1 A proposed decision record answers each question and states go or no-go against the threshold for each of the three, with five runs before and after
- [x] #2 A test shows whether a patch, an environment change and a changed working directory in the test process reach the adapter
- [x] #3 Nothing of the prototype is merged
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
Approved by the human on 2026-12-31: provider claude, model opus, effort high. It ends at the proposed record: the coordinator merges it as proposed, closes the spike with review-debt and files one task per go; nothing is built.
Before any measurement, write down for each of the three candidates (adapters, repository ravdo commands, test modules) the test modules it applies to, and keep that list in the record. Three separate verdicts.
Prototype, isolation tests and the measuring script stay in reports/rv-432/ (ignored by git); the record quotes the isolation tests and their results. The branch holds only the proposed record and the synced records index: no prototype code.
Fork from a clean server that is loaded before any test, not from the test process. Answer by a test for each: patch, environment, working directory, session, signals, time limits. Stay real: conformance suites, one path per adapter, installed copies and pinned frameworks, sandbox and signal tests.
Deliver one script that measures the unchanged tree and the prototype in turns (A B A B, five pairs, one job, median CPU) for the listed modules of each candidate. The coordinator runs it on an idle machine and sends you the numbers for the final verdicts; mark your own numbers as provisional and leave the measured cells open until then.

Launched rv432: provider claude, model opus, effort high.

2026-12-31: the human accepted CDR-0062 as written and closed the follow-up RV-438 as won't do.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
CDR-0062 is merged as proposed (485265e) and waits for the human (review-debt). Forking from a clean, loaded server: repository commands are a go, adapters and test modules are no-goes.
Measured by the coordinator on an idle machine, five one-job pairs each, medians: adapters 45.83 to 36.17 CPU s (21.1%), commands 56.91 to 34.31 (39.7%), 117 test modules 242.85 to 224.14 (7.7%). The threshold is 25%.
All 21 isolation tests pass, repeated by the coordinator: a patch in the test process does not reach the adapter; a changed environment and working directory do, as in a real start.
Nothing of the prototype is merged; it is kept in the coordinator's reports/profile/2026-12-29-suite-speed/rv-432/. The follow-up for commands is filed and waits for the human. Not verified: macOS, and Python other than 3.12. Not user-facing.
<!-- SECTION:FINAL_SUMMARY:END -->
