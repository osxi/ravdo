---
id: RV-370
title: '[PRC-164] S2: the shipped Claude settings are short'
status: Done
assignee:
  - '@rv370'
created_date: '2026-12-23T23:31:20Z'
updated_date: '2026-12-24T00:56:17Z'
field_updated_at:
  status: '2026-12-24T00:56:17.451Z'
  assignee: '2026-12-23T23:57:14.232Z'
  content: '2026-12-24T00:56:17.451Z'
labels:
  - P2
  - size-M
  - lane-process
milestone: m-11
dependencies:
  - RV-343
priority: medium
type: feature
ordinal: 367000
workflow_history:
  - at: '2026-12-23T23:31:21Z'
    status: To Do
  - at: '2026-12-23T23:57:14Z'
    from: To Do
    status: In Progress
  - at: '2026-12-24T00:56:17Z'
    from: In Progress
    status: Done
    checked: {ac: [1, 2, 3, 4], dod: [1, 2, 3, 4, 5]}
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Split from RV-344. Under ADR-0008 the shipped settings are convenience, not the boundary. Their ask rules matter only with [worker] sandbox = "off" (every macOS project): a sandboxed worker gets the deny rules only.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 The generated ask patterns are gone; about ten remain, for the plain spellings of risky commands (at least amend, force-add, --no-verify and ravdo changelog)
- [x] #2 Every deny rule is unchanged, and the settings a sandboxed worker gets are unchanged
- [x] #3 The test that ties the ask rules to approvals.GIT_SHORT is replaced by one that holds the short list
- [x] #4 worker-approvals.md says what an unsandboxed worker is still asked about, and its Known limitations match
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 check --full is green
- [x] #2 Privacy scan is clean
- [x] #3 Worker handoff read; Final Summary written (CIR linked if one was needed)
- [x] #4 Docs updated if behavior changed
- [x] #5 Follow-ups filed as tasks only for user impact or the security boundary; other edge cases are Known limitations lines
<!-- DOD:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Launched rv370: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Shipped: the shipped Claude settings ask before ten plain spellings of risky commands instead of 497 patterns; the deny and allow lists are unchanged (compared by script), and so is what a sandboxed worker gets. Merge 528705c. Checked: check --full green. Hosted CI was waiting for a macOS machine at closing. Not verified: a live Claude Code session with the short list. No CIR: ADR-0008 and worker-approvals.md hold it. Reachable from a fresh start: a launch with [worker] sandbox = off copies the list; installed projects get it by upgrade after a release.
<!-- SECTION:FINAL_SUMMARY:END -->
