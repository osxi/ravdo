---
id: RV-21
title: '[PRE-006] Rust and Go presets'
status: Done
assignee:
  - '@rv21'
created_date: '2026-10-30 03:11'
updated_date: '2026-11-09 03:57'
labels:
  - P3
  - size-S
  - lane-presets
milestone: m-6
dependencies:
  - RV-16
priority: low
type: feature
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
- [x] #1 Rust preset installs on a Cargo.toml fixture with commands wired
- [x] #2 Go preset installs on a go.mod fixture with commands wired
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Worker: codex gpt-6.1-sol effort medium (wave 2026-11-08)

Added bundled rust/go presets and minimal Cargo.toml/go.mod fixtures. Captured RED: both fixture installs left commands empty. Full preset, install and init-question suites passed (4 modules). Choices: cargo fmt --all; Clippy all targets with warnings denied; cargo test; gofmt -w .; go vet ./...; go test ./.... Kept task In Progress for coordinator review; handoff in reports/rv-21-handoff.md.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
CIR-0039 (docs/records/cir/0039-rv-21-rust-and-go-presets.md)
<!-- SECTION:FINAL_SUMMARY:END -->
