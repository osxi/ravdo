---
id: RV-434
title: '[EN-030] Scan whole files first in the privacy scan'
status: In Progress
assignee:
  - '@rv434'
created_date: '2026-12-29T16:01:22Z'
updated_date: '2026-12-29T20:44:57Z'
field_updated_at:
  content: '2026-12-29T20:44:57.460Z'
  status: '2026-12-29T20:44:57.460Z'
  assignee: '2026-12-29T20:44:57.460Z'
labels:
  - P2
  - size-S
  - lane-core
milestone: m-1
dependencies:
  - RV-427
priority: medium
type: chore
ordinal: 431000
workflow_history:
  - at: '2026-12-29T16:01:23Z'
    status: To Do
  - at: '2026-12-29T20:44:57Z'
    from: To Do
    status: In Progress
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
The privacy scan reports exactly the same findings in about half the time. `check` runs it in every project, so users gain as well.

## Evidence
A prototype searches the whole text for cheap necessary conditions and reads line by line only where one matches. In a fresh project `scan` went from 482 to 234 ms; `check`, with the other prototype changes of that moment, from 577 to 333 ms. Findings were equal on this repository (none in 1,178 files) and on 6,000 random files. Neither shows that nothing is missed: this is security work and needs planted positives.

## Scope
`privacy_scan.py`. Each condition must be necessary for its rule; the reason is in a docstring. A rule without a condition is always read line by line.

## Measurement
The coordinator measures before and after on an idle machine with the report of EN-023; timings taken while other workers run do not count. Judge by process counts and by the CPU of the modules named here, never by a single wall time.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 For every rule a planted positive is found with the same path, line and message as before: on the first and the last line, without a final newline, with CRLF, and next to each boundary character of the rule
- [ ] #2 A generated comparison of the old and the new scan over at least 10,000 texts built from fragments that nearly match each rule shows no difference
- [ ] #3 A new rule without a condition is scanned in full, shown by a test
- [ ] #4 A security review of the slice is recorded
- [ ] #5 Median time of `scan` in a fresh project is at most 60% of the baseline over 20 runs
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
Approved by the human on 2026-12-29: provider claude, model opus, effort medium. The full suite limit stays 420 s; a full check that fails on that limit alone may be merged by hand until the review after wave 3.

Launched rv434: provider claude, model opus, effort medium.
<!-- SECTION:NOTES:END -->
