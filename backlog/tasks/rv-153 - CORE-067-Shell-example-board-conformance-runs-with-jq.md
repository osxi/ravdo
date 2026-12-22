---
id: RV-153
title: '[CORE-067] Shell example board conformance runs with jq'
status: Done
assignee: []
created_date: '2026-11-25 03:17'
updated_date: '2026-12-22 17:06'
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

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Pruned 2026-12-22 in RV-336 (plan approved by the human). Won't do: speculative, no user has asked for it. Reopen with a real use.
<!-- SECTION:FINAL_SUMMARY:END -->
