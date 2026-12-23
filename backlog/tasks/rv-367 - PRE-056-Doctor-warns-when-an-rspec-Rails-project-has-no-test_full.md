---
id: RV-367
title: '[PRE-056] Doctor warns when an rspec Rails project has no test_full'
status: Done
assignee:
  - '@rv367'
created_date: '2026-12-23T19:53:33Z'
updated_date: '2026-12-23T21:25:03Z'
field_updated_at:
  status: '2026-12-23T21:25:03.986Z'
  assignee: '2026-12-23T20:27:53.167Z'
  content: '2026-12-23T21:25:03.986Z'
labels:
  - P2
  - size-S
  - lane-presets
milestone: m-3
dependencies: []
priority: medium
type: feature
ordinal: 364000
workflow_history:
  - at: '2026-12-23T19:53:33Z'
    status: To Do
  - at: '2026-12-23T20:27:53Z'
    from: To Do
    status: In Progress
  - at: '2026-12-23T21:25:03Z'
    from: In Progress
    status: Done
    checked: {ac: [1], dod: [1, 2, 3, 4, 5]}
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-195: without commands.test_full, --full falls back to test, which now leaves out system specs. why: user
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 in an rspec Rails project whose test command is rails-tool test and that has no commands.test_full, ravdo doctor warns with the line to add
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
Launched rv367: provider claude, model sonnet, effort medium, headless launcher (live pilot of RV-346).
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
doctor warns with the line to add when an rspec Rails project has no test_full. Merge 52bb954; full check and CI green. Built, corrected and finished by a real headless worker. Not verified: a real Rails app with rspec.
<!-- SECTION:FINAL_SUMMARY:END -->
