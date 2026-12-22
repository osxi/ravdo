---
id: RV-341
title: >-
  [DOC-004] Contributor-facing docs for the flip: CONTRIBUTING, CREDITS, vision,
  README note
status: Done
assignee:
  - '@rv341'
created_date: '2026-12-21 19:23'
updated_date: '2026-12-22 21:07'
labels:
  - P2
  - size-S
  - lane-docs
milestone: m-10
dependencies:
  - RV-336
  - RV-302
priority: medium
type: docs
ordinal: 338000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
README itself is RV-321 and runs after the pruning; this story covers the rest.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 CONTRIBUTING: fork flow; Herdr and asdf are not needed to contribute
- [x] #2 CREDITS lists Backlog.md, GdUnit4 and gdtoolkit (RV-302)
- [x] #3 docs/product/vision.md matches doctor's network release check
- [x] #4 RV-321 notes say the README states "Herdr required for now; a headless launcher follows after the flip"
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
Filed 2026-12-21 from the reviewed go-public plan (human decisions 2026-12-21: accept contributions, keep full history, OS sandbox is the worker boundary, Herdr optional with a headless fallback, long-tail tasks close as won't-fix with a documented limit, S1 lands shortly after the flip).

Batch 13 (approved 2026-12-21, AskUserQuestion): Claude workers only, max 3. W3, sonnet medium, after RV-302 and RV-336.

Launched rv341: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
CIR-0246 (docs/records/cir/0246-rv-341-contributor-docs-for-the-public-flip.md). No follow-ups.
<!-- SECTION:FINAL_SUMMARY:END -->
