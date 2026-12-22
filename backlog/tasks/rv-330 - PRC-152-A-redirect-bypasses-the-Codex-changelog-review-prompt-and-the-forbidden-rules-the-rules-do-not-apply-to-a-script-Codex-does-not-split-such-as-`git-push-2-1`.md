---
id: RV-330
title: >-
  [PRC-152] A redirect bypasses the Codex changelog review prompt and the
  forbidden rules: the rules do not apply to a script Codex does not split, such
  as `git push 2>&1`
status: Done
assignee: []
created_date: '2026-12-21 18:13'
updated_date: '2026-12-22 16:36'
labels:
  - P2
  - size-S
milestone: m-4
dependencies: []
priority: medium
type: spike
ordinal: 327000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-310.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 a decided and recorded answer for `git push 2>&1` and `.ravdo/ravdo changelog accept 1.0.0 2>&1` running unprompted under the shipped Codex rules, and the worker README says what the rules cover
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 check --full is green
- [x] #2 Privacy scan is clean
- [x] #3 Worker handoff read and CIR linked in Final Summary
- [x] #4 Docs updated if behavior changed
- [x] #5 Follow-ups filed as tasks
<!-- DOD:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Answered by RV-340: no Codex rule allows anything, so an unsplit line runs inside the sandbox by design. CIR-0237 (docs/records/cir/0237-rv-340-honest-security-boundary-and-codex-workers-allow-nothing-that-runs-worktree-code.md); worker README and worker-approvals.md say what the rules cover.
<!-- SECTION:FINAL_SUMMARY:END -->
