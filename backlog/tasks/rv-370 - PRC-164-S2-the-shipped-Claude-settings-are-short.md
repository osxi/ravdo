---
id: RV-370
title: '[PRC-164] S2: the shipped Claude settings are short'
status: In Progress
assignee:
  - '@rv370'
created_date: '2026-12-23T23:31:20Z'
updated_date: '2026-12-23T23:57:14Z'
field_updated_at:
  status: '2026-12-23T23:57:14.232Z'
  assignee: '2026-12-23T23:57:14.232Z'
  content: '2026-12-23T23:57:14.233Z'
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
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Split from RV-344. Under ADR-0008 the shipped settings are convenience, not the boundary. Their ask rules matter only with [worker] sandbox = "off" (every macOS project): a sandboxed worker gets the deny rules only.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 The generated ask patterns are gone; about ten remain, for the plain spellings of risky commands (at least amend, force-add, --no-verify and ravdo changelog)
- [ ] #2 Every deny rule is unchanged, and the settings a sandboxed worker gets are unchanged
- [ ] #3 The test that ties the ask rules to approvals.GIT_SHORT is replaced by one that holds the short list
- [ ] #4 worker-approvals.md says what an unsandboxed worker is still asked about, and its Known limitations match
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read; Final Summary written (CIR linked if one was needed)
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks only for user impact or the security boundary; other edge cases are Known limitations lines
<!-- DOD:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Launched rv370: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->
