---
id: RV-394
title: >-
  [CORE-108] The privacy scan reads code files whose names have non-ASCII
  letters
status: Done
assignee:
  - '@coordinator'
created_date: '2026-12-24T15:09:31Z'
updated_date: '2026-12-25T01:04:49Z'
field_updated_at:
  status: '2026-12-25T00:49:59.159Z'
  assignee: '2026-12-25T00:35:57.675Z'
  content: '2026-12-25T01:04:49.459Z'
labels:
  - P2
milestone: m-11
dependencies: []
priority: medium
type: bug
ordinal: 391000
workflow_history:
  - at: '2026-12-24T15:09:31Z'
    status: To Do
  - at: '2026-12-25T00:35:57Z'
    from: To Do
    status: In Progress
  - at: '2026-12-25T00:49:59Z'
    from: In Progress
    status: Done
    checked: {ac: [1], dod: [1, 2, 3, 4, 5]}
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-376.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 a synthetic key in a committed code file named with an accented letter fails `ravdo scan`
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 check --full is green
- [x] #2 Privacy scan is clean
- [x] #3 Worker handoff read; Final Summary written (CIR linked if one was needed)
- [x] #4 Docs updated if behavior changed
- [x] #5 Follow-ups filed as tasks only for user impact or the security boundary; other edge cases are Known limitations lines
<!-- DOD:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
The privacy scan now reads files in the code checkout whose names have a non-ASCII letter. git ls-files quoted those names, so the scan skipped them without a word; it now lists with -z, as the workflow folder already did. Commit f36609f. Checked RED then GREEN: a committed src/café.py holding a synthetic key fails ravdo scan, spelled composed or decomposed. macOS git prints the decomposed name composed (core.precomposeunicode); Linux keeps it decomposed. Both paths passed: locally on macOS, and in hosted CI on Ubuntu (3.11, 3.14) and macOS. check and check --full green. No CIR, no follow-ups. Users get it with the next release (CHANGELOG, Unreleased).
<!-- SECTION:FINAL_SUMMARY:END -->
