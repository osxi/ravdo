---
id: RV-201
title: '[EN-009] Run ravdo''s own ruff through uvx'
status: Done
assignee:
  - '@rv201'
created_date: '2026-11-26 23:17'
updated_date: '2026-11-27 04:38'
labels:
  - P3
  - size-S
  - lane-core
milestone: m-4
dependencies: []
priority: low
type: chore
ordinal: 198000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Human 2026-11-26. Dev tooling only: ravdo stays stdlib-only at runtime and consuming projects never need uv. Removes the coordinator's export PATH=$HOME/.asdf/shims workaround for format. uv is not installed on this machine yet; first uvx run downloads ruff, so Codex workers need it cached.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 format and lint in ravdo.toml run a pinned ruff through uvx, with no asdf shims on PATH
- [x] #2 requirements-dev.txt is gone; setup and doctor no longer install or expect a pip ruff
- [x] #3 uv (MIT/Apache-2.0) is credited and passes the licensing allowlist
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
Approved 2026-11-26 (batch of 12, wave 4): claude sonnet medium. Human: the coordinator installs uv with Astral's standalone installer into ~/.local/bin before wave 4 and runs uvx ruff once to download ruff for sandboxed workers.

Coordinator 2026-11-26: uv 0.13.10 installed at ~/.local/bin (on PATH, no profile edits); ruff 0.14.3 (current pin) and 0.17.6 are in the uv cache.

Launched rv201: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
CIR-0137. setup, format and lint run a pinned uvx ruff@0.14.3; requirements-dev.txt is gone; uv credited; CI installs uv. Doctor's setup hint kept for -m ruff commands (one correction round). Coordinator fixed two tests that needed ruff on PATH. Follow-up RV-214.
<!-- SECTION:FINAL_SUMMARY:END -->
