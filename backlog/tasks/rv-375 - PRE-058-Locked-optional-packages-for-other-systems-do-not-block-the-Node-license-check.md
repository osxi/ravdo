---
id: RV-375
title: >-
  [PRE-058] Locked optional packages for other systems do not block the Node
  license check
status: In Progress
assignee:
  - '@rv375'
created_date: '2026-12-23T23:57:16Z'
updated_date: '2026-12-24T12:29:14Z'
field_updated_at:
  content: '2026-12-24T12:29:14.843Z'
  status: '2026-12-24T12:29:14.842Z'
  assignee: '2026-12-24T12:29:14.843Z'
labels:
  - P2
  - size-S
  - lane-presets
milestone: m-6
dependencies:
  - RV-369
priority: medium
type: feature
ordinal: 372000
workflow_history:
  - at: '2026-12-23T23:57:17Z'
    status: To Do
  - at: '2026-12-24T12:29:14Z'
    from: To Do
    status: In Progress
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-369. Confirmed on real pnpm 12, yarn 1, yarn 4 and bun projects: one esbuild dependency gives 22 unknown licenses, because the packages for other systems are locked but not installed. Why: user.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 A pnpm, yarn or bun project that locks an optional package for another system can pass the licensing check without that package being silently ignored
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
Human decision 2026-12-23: optional packages for another system are printed as not judged on every check, and the check passes. Anything else that is unknown still fails.

Added to batch 16 by the human 2026-12-23 as a Codex slice: provider codex, model gpt-6.1-sol, effort medium. The coordinator commits the diff after reading it; merging and pushing wait for the human's yes on the diff summary (delegation.md, Outside diffs).

Human, 2026-12-23: the coordinator may merge and push this Codex slice without showing the diff first, provided it has read the whole diff, found nothing unexpected, and check --full is green. Anything unexpected still goes to the human.

Launched rv375: provider codex, model gpt-6.1-sol, effort medium.
<!-- SECTION:NOTES:END -->
