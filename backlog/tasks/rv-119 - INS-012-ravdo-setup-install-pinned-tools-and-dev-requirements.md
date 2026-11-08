---
id: RV-119
title: '[INS-012] ravdo setup: install pinned tools and dev requirements'
status: Done
assignee:
  - '@rv119'
created_date: '2026-11-08 17:58'
updated_date: '2026-11-08 18:22'
labels:
  - P2
  - size-M
  - lane-install
milestone: m-3
dependencies: []
priority: medium
type: feature
ordinal: 117000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
One command prepares a fresh checkout or worktree, and an old Python gets a clear message instead of a traceback.

## Why (user value)
On a new machine the system python3 (3.9) makes every ravdo command crash with No module named tomllib, and ruff has to be installed by hand before format and check work. Related: RV-114 (ruff in every worker worktree) and RV-5 (install.sh and doctor).

## Scope
1. framework/ravdo checks the Python version before importing the package and prints: ravdo needs Python 3.11+ (found X); with asdf or mise run: asdf install. The launcher stays 3.6-compatible syntax.
2. [commands].setup in ravdo.toml, run by `ravdo setup` like format and test; core stays tool-agnostic (no asdf in core).
3. This repo sets setup = "asdf install && python3 -m pip install -r requirements-dev.txt" and keeps .tool-versions as the version source.
4. doctor prints `fix: .ravdo/ravdo setup` when setup is configured and a dev tool (ruff) is missing.
5. Docs: first-run steps for a new machine.

## Out of scope
Running setup automatically from other commands; preset defaults for setup (file a follow-up); virtualenv management.

## Verification
Tests for the launcher message under a fake old interpreter, setup dispatch, and the doctor hint.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 framework/ravdo on Python older than 3.11 exits non-zero with the version message and no traceback
- [x] #2 ravdo setup runs [commands].setup and fails clearly when it is unconfigured
- [x] #3 doctor suggests ravdo setup when setup is configured and ruff is missing
- [x] #4 This repo's ravdo.toml defines setup, and the first-run steps are documented
- [x] #5 Follow-up filed for preset setup defaults
- [x] #6 Folds in RV-114: .ravdo/ravdo format and check work in a fresh worktree after ravdo setup, with no PYTHONPATH or PATH tricks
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
Launcher guard in framework/ravdo; setup passthrough in dispatch.py; doctor hint gated on setup + a ruff command + ruff missing; first-run steps in CONTRIBUTING (README points to it). Follow-up filed: preset setup defaults.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
CIR-0041 (docs/records/cir/0041-rv-119-ravdo-setup-and-the-python-guard.md)
<!-- SECTION:FINAL_SUMMARY:END -->
