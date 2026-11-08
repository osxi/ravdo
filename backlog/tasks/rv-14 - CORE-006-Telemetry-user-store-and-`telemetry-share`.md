---
id: RV-14
title: '[CORE-006] Telemetry user store and `telemetry share`'
status: In Progress
assignee:
  - '@rv14'
created_date: '2026-10-30 03:11'
updated_date: '2026-11-08 18:08'
labels:
  - P2
  - size-M
  - lane-core
milestone: m-5
dependencies:
  - RV-12
priority: medium
ordinal: 14000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
A per-user store at ~/.local/share/ravdo/telemetry/ (RAVDO_TELEMETRY_HOME overrides) that `ravdo telemetry share` copies this project's records into, tagged with project, kind and stack.

## Why (user value)
A new project starts with what your other projects learned.

## Scope
Idempotent, keyed by record id; [telemetry] share = ask|auto|never (default ask); with auto, integration runs share after harvest. Nothing leaves the machine.

## Out of scope
Uploading anywhere.

## Verification
Temp-home tests: share twice adds once; tags present; never mode refuses; auto hooks into the integration step.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 `ravdo telemetry share` copies records to the user store once (idempotent) with project, kind and stack tags
- [ ] #2 [telemetry] share is honored: ask prompts, auto runs after harvest, never refuses
- [ ] #3 RAVDO_TELEMETRY_HOME overrides the location
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Worker: claude sonnet effort high (wave 2026-11-08)
<!-- SECTION:NOTES:END -->
