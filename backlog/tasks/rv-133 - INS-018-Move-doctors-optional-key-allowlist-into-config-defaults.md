---
id: RV-133
title: '[INS-018] Move doctor''s optional-key allowlist into config defaults'
status: In Progress
assignee:
  - '@rv133'
created_date: '2026-11-09T04:09:00Z'
updated_date: '2026-12-26T00:43:22Z'
field_updated_at:
  labels: '2026-12-26T00:41:27.275Z'
  content: '2026-12-26T00:43:22.587Z'
  status: '2026-12-26T00:43:22.587Z'
  assignee: '2026-12-26T00:43:22.587Z'
labels:
  - P3
  - size-S
  - lane-install
milestone: m-3
dependencies:
  - RV-129
priority: low
type: chore
ordinal: 130000
workflow_history:
  - at: '2026-12-26T00:43:22Z'
    from: To Do
    status: In Progress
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

2026-12-25 coordinator: approved by the human in batch 18. Codex gpt-6.1-sol medium. The human waived seeing the diff, if the coordinator read all of it, found nothing unexpected and check --full is green. Constraints: (1) The set of keys a preset may set does not grow: known_keys() is built from DEFAULTS, so moving worker.* there would let a preset set worker.sandbox. Test it. (2) No behavior change for a project that sets none of the keys: readers that treat unset as special (launcher, monitor, worker_slots, worker_finish, telemetry settings) keep doing so. (3) CDR-0007: presets.OPTIONAL_KEYS (commands.setup, commands.licenses) folds in too, and both stay preset-settable. (4) Update framework/data/config_shape.json in the slice, as RV-361 did; no version bump and no migration.

Launched rv133: provider codex, model gpt-6.1-sol, effort medium.
<!-- SECTION:NOTES:END -->
