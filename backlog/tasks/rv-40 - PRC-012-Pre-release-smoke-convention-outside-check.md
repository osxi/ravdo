---
id: RV-40
title: '[PRC-012] Pre-release smoke convention outside check'
status: Done
assignee:
  - '@rv40'
created_date: '2026-10-31 00:22'
updated_date: '2026-11-09 03:58'
labels:
  - P2
  - size-S
  - lane-process
milestone: m-4
dependencies: []
priority: medium
type: docs
ordinal: 40000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
Define a configured smoke command that runs outside check, and the rule for when it runs.

## Why (user value)
Some failures (startup, teardown, real window or network) only show in a short real run. Putting it in check makes check slow and flaky; leaving it undefined means it is forgotten before release.

## Scope
A [commands] smoke key and passthrough (like run and shot); doc wording in the release and integration playbooks: bounded, disposable data, fails on errors and crashes, run before a release and after risky integrations, never part of check; presets (PRE-*) supply the real command. doctor reports whether one is configured.

## Out of scope
Writing smoke tests for any stack.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 ravdo smoke runs [commands].smoke and fails with a clear message when none is configured
- [ ] #2 The release and integration docs say when to run it and that it stays outside check
- [ ] #3 A test covers the passthrough and the unconfigured message
<!-- AC:END -->
