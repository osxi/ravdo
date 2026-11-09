---
id: RV-5
title: '[INS-004] install.sh and a full `ravdo doctor`'
status: In Progress
assignee:
  - '@rv5'
created_date: '2026-10-30 03:11'
updated_date: '2026-11-09 04:06'
labels:
  - P2
  - size-M
  - lane-install
milestone: m-3
dependencies:
  - RV-2
  - RV-4
priority: medium
ordinal: 5000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
A one-line install script for the ravdo checkout, and a doctor that checks tools, config, managed-file integrity and available upgrades.

## Why (user value)
Clear first-run failures instead of stack traces.

## Scope
install.sh: check python>=3.11 and git, run framework/ravdo init with the arguments. doctor: python, git, npx/backlog version, configured commands on PATH, ravdo.toml keys valid, managed files match the lock, newer tag available (never fails on that), herdr/claude/codex presence reported as info.

## Out of scope
Auto-installing missing tools.

## Verification
Tests for each doctor finding with fixtures (modified managed file, unknown config key, missing command).
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 install.sh refuses with a clear message on an old Python or without git, and otherwise runs init
- [x] #2 doctor reports modified managed files, unknown config keys and missing commands
- [x] #3 doctor reports a newer tag without failing
- [x] #4 doctor lists discovered plugins, command overrides and the selected board backend, and reports a backend that fails its capabilities call
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Wave 2 (2026-11-08): claude sonnet high, launched without HERDR_WS.

Worker handoff: reports/rv-5-handoff.md (gitignored). AC3 is tested but a fresh install records source=local, so doctor prints 'skipped' until a URL source is recorded (follow-up in the handoff).
<!-- SECTION:NOTES:END -->
