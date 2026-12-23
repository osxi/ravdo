---
id: RV-191
title: '[PRE-022] Node setup without a lockfile uses the packageManager field'
status: Done
assignee:
  - '@rv191'
created_date: '2026-11-26T19:27:00Z'
updated_date: '2026-12-23T19:53:14Z'
field_updated_at:
  status: '2026-12-23T19:53:14.104Z'
  content: '2026-12-23T19:53:14.104Z'
labels:
  - P3
  - size-S
milestone: m-3
dependencies: []
priority: low
type: feature
ordinal: 188000
workflow_history:
  - at: '2026-12-23T19:53:14Z'
    from: In Progress
    status: Done
    checked: {ac: [1], dod: [1, 2, 3, 4, 5]}
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-185.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 with no lockfile and package.json naming pnpm in packageManager, setup runs pnpm install and writes no package-lock.json
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 check --full is green
- [x] #2 Privacy scan is clean
- [x] #3 Worker handoff read and CIR linked in Final Summary
- [x] #4 Docs updated if behavior changed
- [x] #5 Follow-ups filed as tasks
<!-- DOD:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Launched rv191: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Without a lockfile, node setup uses the tool packageManager names. Merge 937f6a6; full check and CI green. Not verified: real pnpm, yarn or bun.
<!-- SECTION:FINAL_SUMMARY:END -->
