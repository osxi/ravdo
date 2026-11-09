---
id: RV-101
title: '[INS-008] Migration runner, changelog reader and ravdo.toml shape check'
status: Done
assignee:
  - '@rv101'
created_date: '2026-11-01 17:51'
updated_date: '2026-11-09 03:59'
labels:
  - P0
  - size-M
  - lane-install
milestone: m-3
dependencies:
  - RV-2
priority: high
type: feature
ordinal: 99000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
A migration runner, a changelog reader and a CI shape check, so `ravdo upgrade` (RV-4) can run migrations and print changelog entries. Split from RV-4 on 2026-11-01.

## Why (user value)
Upgrades change project files only through ordered, idempotent, tested migrations, and every ravdo.toml shape change is announced.

## Scope
Contract with RV-4 (written before spawning, do not renegotiate):
- New module framework/lib/ravdo/migrations.py: `pending(root, old, new) -> list[Migration]` and `run(project, old, new) -> list[str]` (ids applied, in version order). Migrations live in framework/migrations/NNNN_slug.py, each with `VERSION` (the release that introduces it) and an idempotent `apply(project: Path) -> None`. Run migrations with old < VERSION <= new, once, in order.
- New module framework/lib/ravdo/changelog.py: `entries(changelog_text, old, new) -> list[str]` returning the CHANGELOG.md entries for versions after old up to new, newest first.
- A check (in the check pipeline or unit test) that fails when the ravdo.toml shape (config defaults keys) differs from the last released snapshot without a migration and a CHANGELOG line.
- Version compare helper shared by both.
- Does not edit cli.py (RV-4 owns the command wiring) and does not touch lock.py.

## Out of scope
The upgrade command, fetching a release, hashes and the lock (RV-4). Real migrations beyond one fixture.

## Verification
Unit tests: ordering, run-once, re-run no-op, version bounds, changelog slicing, shape check fails and passes.

## Decisions
See RV-4 and the install lock design in framework/lib/ravdo/lock.py.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 pending and run apply migrations with old < VERSION <= new once, in order; re-running is a no-op
- [x] #2 changelog entries between two versions are returned newest first
- [x] #3 A changed ravdo.toml defaults shape without a migration and a CHANGELOG line fails the check
- [x] #4 Unit tests cover the paths above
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
Claimed 2026-11-01 by coordinator. Provider/model/effort: claude/sonnet/medium.

RV-112 reconcile (2026-11-08): #1 check --full green (113s, CIR-0018), which includes the privacy scan; #3 CIR-0018 linked; #4 CHANGELOG and config shape added; #5 work handed to RV-4 and RV-26, both Done.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Merged. Runner, changelog reader and shape check done. See CIR-0018.
<!-- SECTION:FINAL_SUMMARY:END -->
