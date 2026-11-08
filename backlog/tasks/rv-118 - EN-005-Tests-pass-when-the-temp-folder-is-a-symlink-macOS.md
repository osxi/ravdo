---
id: RV-118
title: '[EN-005] Tests pass when the temp folder is a symlink (macOS)'
status: In Progress
assignee:
  - '@rv118'
created_date: '2026-11-08 17:58'
updated_date: '2026-11-08 18:08'
labels:
  - P1
  - size-S
  - lane-core
milestone: m-1
dependencies: []
priority: high
type: bug
ordinal: 116000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
The fast and full test suites pass on macOS with the default TMPDIR.

## Why (user value)
On macOS /var is a symlink to /private/var, so a fresh machine sees 8 failing test modules (test_check, test_check_runner, test_dispatch, test_monitor, test_notifier, test_records_store, test_release, test_telemetry_store) and check fails. With TMPDIR set to a non-symlinked folder all 43 modules pass.

## Cause
Tests and fixtures compare an unresolved temp path with a resolved one, e.g. tests/fixtures/ravdo-records-synthetic asserts Path.cwd() == ROOT, and test_dispatch expects root=/var/... while the plugin reports /private/var/....

## Scope
Resolve temp roots once where tests create them (Path(...).resolve()), and make fixtures compare resolved paths. Decide per case whether product code should report resolved roots; if it should, change it and say so in the CIR.

## Out of scope
Other platform differences.

## Verification
Run the suites with TMPDIR pointing at a symlinked folder (works on Linux too: make a symlink to a temp dir), RED before, GREEN after.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 python3 tests/run.py and --full pass with TMPDIR pointing at a symlinked folder
- [ ] #2 A regression test runs at least one plugin-backed suite under a symlinked temp root on any OS
- [ ] #3 check --jobs 4 passes on macOS without overriding TMPDIR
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
Worker: codex gpt-6.1-sol effort medium (wave 2026-11-08)
<!-- SECTION:NOTES:END -->
