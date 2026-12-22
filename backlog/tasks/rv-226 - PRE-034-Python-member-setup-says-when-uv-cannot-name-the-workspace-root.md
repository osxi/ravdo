---
id: RV-226
title: '[PRE-034] Python member setup says when uv cannot name the workspace root'
status: Done
assignee: []
created_date: '2026-11-27 23:24'
updated_date: '2026-12-22 17:06'
labels:
  - P3
  - size-S
milestone: m-3
dependencies: []
priority: low
type: bug
ordinal: 223000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-208.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 in a folder with a [project] table below a uv.lock, a failing `uv workspace dir` is reported on stderr or fails setup
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read and CIR linked in Final Summary
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks
<!-- DOD:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Pruned 2026-12-22 in RV-336 (plan approved by the human). Won't fix: recorded as a line under Known limitations in framework/docs/process/presets.md.
<!-- SECTION:FINAL_SUMMARY:END -->
