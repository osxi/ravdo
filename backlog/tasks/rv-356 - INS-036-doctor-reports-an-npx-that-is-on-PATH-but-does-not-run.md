---
id: RV-356
title: '[INS-036] doctor reports an npx that is on PATH but does not run'
status: Done
assignee: []
created_date: '2026-12-23 15:07'
updated_date: '2026-12-23 15:17'
labels:
  - P1
  - size-S
  - lane-install
milestone: m-10
dependencies: []
priority: high
type: bug
ordinal: 353000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
With Node.js from asdf and no version set, the npx shim is on PATH but fails. init then skips the kickoff task and the board starts empty, while doctor reports npx as ok and ends clean. Approved by the human 2026-12-23 to land before the public flip (RV-342).
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 doctor runs npx in the project, and when it fails says so with the reason and what to do
- [x] #2 a working npx is still reported as ok
- [x] #3 the Known limitations line in docs/guide.md matches the new behavior
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 check --full is green
- [x] #2 Privacy scan is clean
- [x] #3 Worker handoff read and CIR linked in Final Summary
- [x] #4 Docs updated if behavior changed
- [x] #5 Follow-ups filed as tasks only for user impact or the security boundary; other edge cases are Known limitations lines
<!-- DOD:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
doctor runs npx in the project and says why when it fails. A notice, not a failure. Record: docs/records/cir/0252-rv-356-doctor-reports-an-npx-that-does-not-run.md
<!-- SECTION:FINAL_SUMMARY:END -->
