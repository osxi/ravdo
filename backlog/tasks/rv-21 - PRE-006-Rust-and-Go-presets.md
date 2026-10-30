---
id: RV-21
title: '[PRE-006] Rust and Go presets'
status: To Do
assignee: []
created_date: '2026-10-30 03:11'
labels:
  - P3
  - size-S
  - lane-presets
milestone: m-6
dependencies:
  - RV-16
priority: low
ordinal: 21000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
Rust (cargo test/clippy/fmt) and Go (go test/vet/gofmt) presets.

## Why (user value)
Systems-language projects install with working commands.

## Scope
Two small preset files and fixtures.

## Out of scope
Cross-compilation and release.

## Verification
Fixture installs.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Rust preset installs on a Cargo.toml fixture with commands wired
- [ ] #2 Go preset installs on a go.mod fixture with commands wired
<!-- AC:END -->
