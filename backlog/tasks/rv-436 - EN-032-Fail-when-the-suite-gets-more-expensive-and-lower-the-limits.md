---
id: RV-436
title: '[EN-032] Fail when the suite gets more expensive, and lower the limits'
status: Done
assignee:
  - '@rv436'
created_date: '2026-12-29T16:01:25Z'
updated_date: '2026-12-31T10:33:18Z'
field_updated_at:
  status: '2026-12-31T10:33:18.738Z'
  assignee: '2026-12-30T20:39:14.939Z'
  labels: '2026-12-29T18:24:27.174Z'
  content: '2026-12-31T10:33:18.738Z'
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
  - at: '2026-12-31T10:33:18Z'
    from: In Progress
    status: Done
    checked: {ac: [1, 2, 3, 4, 5], dod: [1, 2, 3, 4, 5]}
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
- [x] #1 A decision record that supersedes CDR-0032 is accepted by the human before the limits change
- [x] #2 Both limits are below today's 180 and 420 s and no higher than the measured time plus the accepted margin
- [x] #3 A seeded test that uses 10 s of CPU and one that sleeps for 10 s are each named in the output, and a seeded growth of the process total beyond its margin is reported with the total
- [x] #4 Two full runs in a row on an idle machine pass, and a busy machine does not cause a false failure
- [x] #5 The record compares the baseline of EN-023 with the end state: wall time, CPU, processes and coverage for both tiers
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
The human, 2026-12-30, in the review after wave 3: 60 s, 120 s and 400 CPU s stay goals. RV-432 and RV-437 are deferred and no longer block this task; if either lands later, lower the limits again. Nothing of this task is merged before the human accepts the record that supersedes CDR-0032.

Launched rv436: provider claude, model opus, effort high.

The coordinator changed the branch after the worker's handoff: the list of expensive tests grew from 10 to 15, and the time limits are the test job inside check plus 15%, because the first pair (149 s fast) failed on an idle machine. The branch also carries one change outside this task: a doubled Backlog.md entry is gone from the changelog.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
A full run of ravdo's suite now also fails when it starts more than 90,278 processes, or when a test that is not one of 15 listed ones takes over 9.5 s. The time limits went from 180 to 175 s (fast) and from 420 to 392 s (full). A busy machine, CI and macOS judge none of this. The human accepted CDR-0061 on 2026-12-31; it supersedes CDR-0032 and holds the measurements and the distance to the goals of 60 s, 120 s and 400 CPU s, which are not met. Merged in 85ab4fa; check --full passed (test job 309 s, 87,861 processes) and hosted CI passed on Ubuntu and macOS. Only ravdo's own suite is affected; nothing changes for users. No CIR needed.
<!-- SECTION:FINAL_SUMMARY:END -->
