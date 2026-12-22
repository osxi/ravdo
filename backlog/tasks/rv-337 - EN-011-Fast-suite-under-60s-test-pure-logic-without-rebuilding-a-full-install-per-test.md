---
id: RV-337
title: >-
  [EN-011] Fast suite under 60s: test pure logic without rebuilding a full
  install per test
status: Done
assignee:
  - '@rv337'
created_date: '2026-12-21 19:23'
updated_date: '2026-12-22 16:44'
labels:
  - P1
  - size-L
  - lane-core
milestone: m-10
dependencies: []
priority: high
type: feature
ordinal: 334000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Measured 2026-12-21: the fast suite is 1,166s of module time; test_upgrade (243s) and test_changelog_check (224s) are 40% of it. Cause: pure logic is tested through a full `ravdo init` plus a real `check` or `upgrade` in subprocesses, rebuilt for every test. Contributors feel this first.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 Changelog guard: the parser is unit-tested directly; two or three end-to-end tests remain
- [x] #2 Upgrade: source trees and an installed template are built once per class and copied per test
- [ ] #3 The remaining install and upgrade end-to-end tests are marked slow (full only)
- [x] #4 Coverage of the moved cases is not reduced (every old assertion maps to a new test)
- [x] #5 Fast suite module time is reported before and after in the CIR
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
Filed 2026-12-21 from the reviewed go-public plan (human decisions 2026-12-21: accept contributions, keep full history, OS sandbox is the worker boundary, Herdr optional with a headless fallback, long-tail tasks close as won't-fix with a documented limit, S1 lands shortly after the flip).

Batch 13 (approved 2026-12-21, AskUserQuestion): Claude workers only, max 3. W1, sonnet high, size L. Report fast-suite module time before and after in the CIR.

Launched rv337: provider claude, model sonnet, effort high.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
CIR-0238 (docs/records/cir/0238-rv-337-the-fast-suite-tests-pure-logic-directly-and-copies-installs-from-a-template.md). Criterion #3 met in part; the rest and the 60s target move to RV-350 (EN-013).
<!-- SECTION:FINAL_SUMMARY:END -->
