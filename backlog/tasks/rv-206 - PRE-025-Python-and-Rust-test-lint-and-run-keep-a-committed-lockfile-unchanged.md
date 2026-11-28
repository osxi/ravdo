---
id: RV-206
title: >-
  [PRE-025] Python and Rust test, lint and run keep a committed lockfile
  unchanged
status: Done
assignee:
  - '@rv206'
created_date: '2026-11-27 03:53'
updated_date: '2026-11-28 17:39'
labels:
  - P3
  - size-S
milestone: m-3
dependencies: []
priority: low
type: bug
ordinal: 203000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-190.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 with a stale uv.lock or Cargo.lock, the preset's test, lint and run commands leave it byte for byte unchanged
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
Approved 2026-11-27 (batch of 12, wave 2): claude sonnet medium. After RV-207 (python-tool); Cargo via test stubs.

Launched rv206: provider claude, model sonnet, effort medium.

review-debt (coordinator 2026-11-27): judge that preset test, lint and run fail on a stale lockfile (--locked), not run against it (--frozen); upgraded Python projects feel this after a manifest edit. Rust side verified only against a Cargo stub.

2026-11-28 human: accepted --locked for test, lint and run (fail on a stale lockfile, leave it unchanged). review-debt cleared.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
CIR-0141 (docs/records/cir/0141-rv-206-python-and-rust-test-lint-and-run-keep-a-committed-lockfile-unchanged.md). Follow-ups: RV-219 RV-220 RV-221 .
<!-- SECTION:FINAL_SUMMARY:END -->
