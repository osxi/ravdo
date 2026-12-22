---
id: RV-133
title: '[INS-018] Move doctor''s optional-key allowlist into config defaults'
status: To Do
assignee: []
created_date: '2026-11-09 04:09'
updated_date: '2026-12-22 17:06'
labels:
  - P3
  - size-S
  - lane-install
  - good-first-issue
milestone: m-3
dependencies:
  - RV-129
priority: low
type: chore
ordinal: 130000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-5: doctor_checks.py keeps an allowlist of known optional keys (worker.*, release.adapter, telemetry.store and others) missing from config.DEFAULTS, because adding them changes the config shape. Do it with a release so the shape snapshot and CHANGELOG move together.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Every key doctor accepts comes from config.DEFAULTS or an open table, with no separate allowlist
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
2026-11-28 coordinator: RV-223 added the optional key check.changelog_guard to doctor's OPTIONAL_KEYS; move it with the rest.
<!-- SECTION:NOTES:END -->
