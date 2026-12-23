---
id: RV-367
title: '[PRE-056] Doctor warns when an rspec Rails project has no test_full'
status: To Do
assignee: []
created_date: '2026-12-23T19:53:33Z'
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
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-195: without commands.test_full, --full falls back to test, which now leaves out system specs. why: user
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 in an rspec Rails project whose test command is rails-tool test and that has no commands.test_full, ravdo doctor warns with the line to add
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read; Final Summary written (CIR linked if one was needed)
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks only for user impact or the security boundary; other edge cases are Known limitations lines
<!-- DOD:END -->
