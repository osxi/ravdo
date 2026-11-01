---
id: RV-96
title: '[CORE-060] Worker launch bases worktrees on the repo''s default branch'
status: In Progress
assignee:
  - '@rv96'
created_date: '2026-11-01 15:56'
updated_date: '2026-11-01 18:57'
labels:
  - P2
  - size-S
  - lane-core
milestone: m-9
dependencies: []
priority: medium
type: bug
ordinal: 94000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Found in the RV-25 scratch run (2026-10-31).

The launcher passes --base main. In a project whose branch is master, or anything else, launch fails with 'invalid reference: main' and nothing says why. Use [policy] or the repo's current default branch, and make init record it.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Launch works in a repo whose default branch is not main
- [ ] #2 worker watch uses the same base
- [ ] #3 Test covers a non-main default branch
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
Claimed 2026-11-01 by coordinator. Provider/model/effort: codex/gpt-6.1-sol/medium.
<!-- SECTION:NOTES:END -->
