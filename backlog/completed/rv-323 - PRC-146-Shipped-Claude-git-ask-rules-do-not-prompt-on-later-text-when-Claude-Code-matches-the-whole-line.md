---
id: RV-323
title: >-
  [PRC-146] Shipped Claude git ask rules do not prompt on later text when Claude
  Code matches the whole line
status: Done
assignee: []
created_date: '2026-12-21 17:00'
updated_date: '2026-12-21 17:19'
labels:
  - P3
  - size-S
milestone: m-4
dependencies: []
priority: low
type: feature
ordinal: 320000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-317.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 `git commit -m x; echo ${HOME}; echo -p` runs unprompted in a live worker while `git commit -m x -p` still prompts
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read and CIR linked in Final Summary
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks
<!-- DOD:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Decided by the human 2026-12-21: won't do. Keep the later-word git ask rules and accept over-prompting (CDR-0027 accepted).
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Closed as decided, won't do: CDR-0027 accepted (keep the rules, accept the prompts).
<!-- SECTION:FINAL_SUMMARY:END -->
