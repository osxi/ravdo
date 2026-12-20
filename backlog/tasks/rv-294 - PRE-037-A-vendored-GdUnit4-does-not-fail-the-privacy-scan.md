---
id: RV-294
title: '[PRE-037] A vendored GdUnit4 does not fail the privacy scan'
status: Done
assignee:
  - '@rv294'
created_date: '2026-12-13 23:39'
updated_date: '2026-12-20 23:23'
labels:
  - P2
  - size-S
  - lane-presets
milestone: m-6
dependencies: []
priority: medium
type: bug
ordinal: 291000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-126.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 `check` passes on a fresh Godot project with GdUnit4 6.2.3 in `addons/` and no hand edit (related to RV-291, not in its criteria).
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
Approved by the human 2026-12-20 (interactive) as batch 11, wave 1, Godot/tests lane: claude sonnet medium. No network: use a synthetic vendored fixture.

Launched rv294: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Godot preset sets privacy.skip_prefixes = ["addons/gdUnit4/"] (CIR-0215). Criterion verified on a synthetic vendored fixture, not the real 6.2.3 (no network); the prefix skip covers any finding in the addon. Reachable via ravdo init; existing projects add the key by hand (CHANGELOG).
<!-- SECTION:FINAL_SUMMARY:END -->
