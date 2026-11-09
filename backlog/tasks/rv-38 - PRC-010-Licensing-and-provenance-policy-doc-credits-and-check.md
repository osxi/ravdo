---
id: RV-38
title: '[PRC-010] Licensing and provenance policy: doc, credits and check'
status: Done
assignee:
  - '@rv38'
created_date: '2026-10-31 00:22'
updated_date: '2026-11-09 03:58'
labels:
  - P1
  - size-M
  - lane-process
milestone: m-4
dependencies: []
priority: high
type: feature
ordinal: 38000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
Ship a licensing policy page, a credits convention and a check that enforces them, driven by [licensing] in ravdo.toml.

## Why (user value)
AGENTS.md tells workers that only allowlisted licenses may land and must be credited, but there is no policy page, no place to record credits and nothing that fails when a rule is broken.

## Scope
licensing.md in the framework docs: what may come in, who adds third-party material (a human, deliberately), the allowlist table with the obligation for each license, what is never allowed, what must ship with a release. A credits file convention and an optional registry (path, source, author, license, date, modification, hash) for third-party files, checked in check when [licensing] enables it. mode and allowlist come from config.

## Out of scope
Choosing a license for the user's project; legal advice; scanning dependency manifests per stack (presets).

## Verification
Tests with fixture registries: an unlisted license, a missing hash, a file missing from credits.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 licensing.md exists, uses the configured allowlist and mode, and names no project
- [x] #2 A registry and credits convention exist and check fails on an unregistered or unallowed third-party file
- [x] #3 The check is off unless [licensing] enables it, and tests cover pass and each failure
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Added licensing.py, [licensing] check/registry/credits/third_party keys, licensing.md, tests/test_licensing.py.
<!-- SECTION:NOTES:END -->
