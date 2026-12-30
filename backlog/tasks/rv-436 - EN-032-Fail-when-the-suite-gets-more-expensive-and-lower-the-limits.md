---
id: RV-436
title: '[EN-032] Fail when the suite gets more expensive, and lower the limits'
status: In Progress
assignee:
  - '@rv436'
created_date: '2026-12-29T16:01:25Z'
updated_date: '2026-12-30T20:39:14Z'
field_updated_at:
  labels: '2026-12-29T18:24:27.174Z'
  content: '2026-12-30T20:39:14.939Z'
  status: '2026-12-30T20:39:14.939Z'
  assignee: '2026-12-30T20:39:14.939Z'
labels:
  - P2
  - size-M
  - lane-process
milestone: m-1
dependencies:
  - RV-428
  - RV-429
  - RV-430
  - RV-431
  - RV-433
  - RV-434
  - RV-435
priority: medium
type: chore
ordinal: 433000
workflow_history:
  - at: '2026-12-29T16:01:25Z'
    status: To Do
  - at: '2026-12-30T20:39:14Z'
    from: To Do
    status: In Progress
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
A new expensive test or a slow growth of the suite is seen when it lands, and the gains of EN-024 to EN-031 and EN-033 are kept.

## Why
The full suite went from 1137 to 941 CPU s with RV-402 and is back at about 1500. The wall limit of 420 s did not show it: the base run took 419.2 s. The limits of CDR-0032 are judged by wall time and only on an idle machine.

## Proposal
Lower both suite limits to what the finished work measures plus a margin, never above today's 180 and 420 s. Add a budget on the process total, which repeats within 0.2%, with a margin of its own that is much smaller than the one for time. Name expensive tests by their own wall time and CPU, with a limit far above the variation and a list of the known expensive ones that may only shrink; one test's share is too small to show in the total. The CPU of the whole suite is reported and not enforced, because it varies by about 10%. This changes CDR-0032, so it needs a record that supersedes it.

## Goals
60 s fast, 120 s full and 400 CPU s are goals, not criteria here: the known savings do not reach them. Report the distance. The human, 2026-12-29: they stay goals, and measured results are reviewed after wave 3 (RV-429, RV-430, RV-433) before the later waves start.

## Open questions
- [x] Should a breached process budget fail `check --full`, or only be reported for the first release cycle? The human, 2026-12-29: it fails right away, judged only on an idle machine like the time limits.
- [x] Which margins? The human, 2026-12-29: 15% for wall time, 3% for the process total.

## Records
CDR-0030, CDR-0031, CDR-0032, CIR-0261, RV-338, RV-408, RV-417.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 A decision record that supersedes CDR-0032 is accepted by the human before the limits change
- [ ] #2 Both limits are below today's 180 and 420 s and no higher than the measured time plus the accepted margin
- [ ] #3 A seeded test that uses 10 s of CPU and one that sleeps for 10 s are each named in the output, and a seeded growth of the process total beyond its margin is reported with the total
- [ ] #4 Two full runs in a row on an idle machine pass, and a busy machine does not cause a false failure
- [ ] #5 The record compares the baseline of EN-023 with the end state: wall time, CPU, processes and coverage for both tiers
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
The human, 2026-12-30, in the review after wave 3: 60 s, 120 s and 400 CPU s stay goals. RV-432 and RV-437 are deferred and no longer block this task; if either lands later, lower the limits again. Nothing of this task is merged before the human accepts the record that supersedes CDR-0032.

Launched rv436: provider claude, model opus, effort high.
<!-- SECTION:NOTES:END -->
