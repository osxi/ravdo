---
id: RV-365
title: '[PRC-163] Write a CIR only when it holds what a reader cannot find elsewhere'
status: Done
assignee:
  - '@rv365'
created_date: '2026-12-23T18:16:00Z'
updated_date: '2026-12-28T15:21:22Z'
field_updated_at:
  status: '2026-12-23T19:53:08.367Z'
  content: '2026-12-28T15:21:22.832Z'
labels:
  - docs
milestone: m-10
dependencies: []
priority: high
type: chore
ordinal: 362000
workflow_history:
  - at: '2026-12-23T19:53:08Z'
    from: In Progress
    status: Done
    checked: {ac: [1, 2, 3], dod: [1, 2, 3, 4, 5]}
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Decision: CDR-0038. The human asked for fewer, more useful records.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 The process docs, worker contract, handoff template, worker finish reminder, CONTRIBUTING and this board's Definition of Done ask for a CIR only in the cases CDR-0038 lists, and otherwise for a Final Summary with what shipped, the merge commit, how it was checked and what was not verified
- [x] #2 A handoff says 'not needed' or gives the reason and a draft, and records new cir --from-handoff refuses a 'not needed' section with a clear message
- [x] #3 Existing CIRs are unchanged
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 check --full is green
- [x] #2 Privacy scan is clean
- [x] #3 Worker handoff read and CIR linked in Final Summary
- [x] #4 Docs updated if behavior changed
- [x] #5 Follow-ups filed as tasks only for user impact or the security boundary; other edge cases are Known limitations lines
<!-- DOD:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Launched rv365: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
The docs, templates, finish reminder and Definition of Done ask for a CIR only in the CDR-0038 cases; records new cir --from-handoff refuses 'Not needed'. Merge 0a269f4; full check and CI green.
<!-- SECTION:FINAL_SUMMARY:END -->
