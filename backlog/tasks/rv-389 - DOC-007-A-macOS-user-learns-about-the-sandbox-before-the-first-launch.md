---
id: RV-389
title: '[DOC-007] A macOS user learns about the sandbox before the first launch'
status: Done
assignee:
  - '@rv389'
created_date: '2026-12-24T03:15:26Z'
updated_date: '2026-12-24T06:16:39Z'
field_updated_at:
  status: '2026-12-24T06:16:39.790Z'
  assignee: '2026-12-24T05:25:46.623Z'
  content: '2026-12-24T06:16:39.790Z'
labels:
  - P2
  - size-S
  - lane-docs
milestone: m-3
dependencies: []
priority: medium
type: docs
ordinal: 386000
workflow_history:
  - at: '2026-12-24T03:15:26Z'
    status: To Do
  - at: '2026-12-24T05:25:46Z'
    from: To Do
    status: In Progress
  - at: '2026-12-24T06:16:39Z'
    from: In Progress
    status: Done
    checked: {ac: [1, 2], dod: [1, 2, 3, 4, 5]}
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
A macOS user knows, before launching a worker, that they must choose to run without the sandbox and what that means.

## Why (user value)
Why: user. Two reviewers found this independently. The README says "You need Linux or macOS". On macOS the default Claude launch refuses (`unavailable` in `framework/lib/ravdo/worker_sandbox.py`), and the way on is `sandbox = "off"`, which runs workers with the user's permissions. The README does not say so; the guide does. `doctor` prints only that the sandbox is tested on Linux only, with no setting to change, and still ends `doctor: clean`. Confirmed on main at c2bddfe on 2026-12-23 by reading the code. Not run on a Mac.

## Scope
The README requirements and the sandbox line of `doctor`.

## Out of scope
Making the sandbox work on macOS (CORE-106).

## Verification
Failing test first; the relevant full suites; `check --full` at the merge. The README stays within its word limit.

## Decisions
ADR-0008, CDR-0035.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 The README requirements say what macOS users must choose, and what they give up
- [x] #2 On macOS doctor says that launch will refuse and names the setting (tested with a fake platform)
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
Batch 16 approved by the human 2026-12-23: provider claude, model sonnet, effort medium, wave 4.

RV-381 also edits the README; start from main after it is merged. RV-386 (doctor probes) is in the next batch: change only the sandbox line in doctor.

Launched rv389: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Shipped: the README requirements and doctor's sandbox line say that worker launch refuses Claude workers on macOS until sandbox = "off" is set, and what that gives up. Merge 2dd9f2b. Checked: check --full green, Linux CI green; the doctor test fakes macOS. Not verified: a real Mac (RV-390 needs one). doctor still ends clean, because a machine that launches no workers is fine. No CIR needed. Reachable: README Quickstart, then doctor.
<!-- SECTION:FINAL_SUMMARY:END -->
