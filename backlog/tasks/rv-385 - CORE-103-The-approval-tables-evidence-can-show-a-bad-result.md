---
id: RV-385
title: '[CORE-103] The approval table''s evidence can show a bad result'
status: In Progress
assignee:
  - '@rv385'
created_date: '2026-12-24T03:15:22Z'
updated_date: '2026-12-24T05:46:54Z'
field_updated_at:
  content: '2026-12-24T05:46:54.356Z'
  status: '2026-12-24T05:46:54.356Z'
  assignee: '2026-12-24T05:46:54.356Z'
labels:
  - P2
  - size-M
  - lane-core
milestone: m-5
dependencies:
  - RV-381
  - RV-383
  - RV-384
priority: medium
type: bug
ordinal: 382000
workflow_history:
  - at: '2026-12-24T03:15:22Z'
    status: To Do
  - at: '2026-12-24T05:46:54Z'
    from: To Do
    status: In Progress
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
The evidence a human sees when approving a model includes failures, corrections and what is not known.

## Why (user value)
Why: user. Two reviewers found this independently. In this project's store on 2026-12-23:

- `accepted` is true in every record and never false; harvest derives it from the merge.
- `finish` records `check_full` only after a pass: 213 true and 0 false.
- `corrections` is known for 58 tasks, about a quarter.
- One unpriced slice makes a row's cost unknown (`framework/lib/ravdo/telemetry/suggest.py`), so small PRC tasks on sonnet at medium effort show `unknown cost` for all 42 slices.
- Model versions are pooled under one alias (`allowed_model`), so an old version's record speaks for a new one.

## Scope
What `finish` and `worker send` record, and how `suggest` and the approval table show it. If PRC-167 also changes `worker.py`, run the two one after the other.

## Out of scope
Choosing a model automatically (a vision non-goal).

## Verification
Failing test first; the relevant full suites; `check --full` at the merge.

## Decisions
None apply yet; propose a CDR if the meaning of `accepted` changes.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 A finish that failed its full check and later passed leaves both facts in the store, and suggest shows them
- [ ] #2 worker send correction rounds are counted unless the coordinator recorded a number
- [ ] #3 A row with some unpriced slices shows the average of the priced ones and how many there were, and names the model versions behind the row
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
Batch 16 approved by the human 2026-12-23: provider claude, model opus, effort medium, wave 4.

Decided (human, 2026-12-23): 'accepted' keeps its meaning (the slice was merged); failed full checks are stored and shown separately. A CDR that says this may be written as accepted.

RV-381 changed when finish runs the full check: a failure is now recorded before anything lands.

Launched rv385: provider claude, model opus, effort medium.
<!-- SECTION:NOTES:END -->
