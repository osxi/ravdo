---
id: RV-153
title: '[CORE-067] Shell example board conformance runs with jq'
status: To Do
assignee: []
created_date: '2026-11-25 03:17'
labels:
  - P3
  - size-S
  - lane-core
milestone: m-9
dependencies: []
priority: low
type: chore
ordinal: 150000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-78: the shell-board change was only syntax-checked; jq is absent on the integration machine, so ShellExampleTest skips.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 ShellExampleTest runs unskipped and passes on a machine with jq
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read and CIR linked in Final Summary
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks
- [ ] #6 check --full is green
<!-- DOD:END -->
