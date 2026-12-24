---
id: RV-364
title: >-
  [CORE-094] Files the worker sandbox holds stay held when the host replaces
  them
status: Done
assignee:
  - '@rv364'
created_date: '2026-12-23T18:05:00Z'
updated_date: '2026-12-24T00:43:10Z'
field_updated_at:
  status: '2026-12-24T00:43:10.843Z'
  assignee: '2026-12-23T23:33:23.607Z'
  labels: '2026-12-23T23:31:23.203Z'
  content: '2026-12-24T00:43:10.843Z'
labels:
  - security
  - P2
  - size-M
  - lane-process
milestone: m-11
dependencies: []
priority: medium
type: bug
ordinal: 361000
workflow_history:
  - at: '2026-12-23T23:33:23Z'
    from: To Do
    status: In Progress
  - at: '2026-12-24T00:43:10Z'
    from: In Progress
    status: Done
    checked: {ac: [1, 2], dod: [1, 2, 3, 4, 5]}
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
From RV-343. The sandbox holds a single file only until the host replaces it; the next worker command is held again. Known gap in SECURITY.md and CDR-0035.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 A worker command that is already running cannot write HEAD, index or packed-refs after a commit, branch switch or gc in the main checkout, or worker commands detect that it did
- [x] #2 It cannot read a credential file that the host replaced, such as ~/.claude.json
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
Batch 15, 2026-12-23: CDR-0035 passed over a separate clone per worker as too large a redesign; do not reopen that here. Criterion 1 may be met by detection, criterion 2 may not. If criterion 2 cannot be met inside the scope, say so with evidence in the handoff and leave it open.

Launched rv364: provider claude, model opus, effort high.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Shipped: a worker's shell can no longer read a credential file that is replaced while its command runs (home is hidden and the rest shown again), and ravdo worker commands warn when HEAD, the index or a ref of the main checkout was changed in the race. Merge 9ac5703, one correction round. Checked: check --full green; by the coordinator live with and without the change: the replaced synthetic credential was readable without it and hidden with it, the git holds stayed, and lint, doctor and four test modules ran inside. Hosted CI was still waiting for a macOS machine at closing. Not verified: the git race with a live worker, and an interactive worker with home hidden (the next launch shows it). No CIR: CDR-0045 and worker-sandbox.md hold it. Reachable from a fresh start: launch a sandboxed Claude worker.
<!-- SECTION:FINAL_SUMMARY:END -->
