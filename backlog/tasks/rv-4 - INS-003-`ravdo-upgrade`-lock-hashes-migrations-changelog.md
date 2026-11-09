---
id: RV-4
title: '[INS-003] `ravdo upgrade`: lock, hashes, migrations, changelog'
status: Done
assignee:
  - '@rv4'
created_date: '2026-10-30 03:11'
updated_date: '2026-11-09 03:57'
labels:
  - P0
  - size-L
  - lane-install
milestone: m-3
dependencies:
  - RV-2
priority: high
type: feature
ordinal: 4000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
`ravdo upgrade [--check] [--to vX] [--from path|url] [--force]` moves an installed project to a newer framework version.

## Why (user value)
Fixes and process lessons reach every project that uses ravdo, safely.

## Scope
Needs a clean tree. Fetch the target tag (shallow clone to a temp dir) or a local path. Compare managed-file hashes with the lock; refuse and list the files when they differ (unless --force). Replace .ravdo/, re-render managed blocks, run migrations newer than the old version in order (idempotent apply(project)), rewrite the lock, print the CHANGELOG entries in between, commit 'Upgrade ravdo vA -> vB'. `--check` only reports. Self mode: print 'self-hosted: nothing to upgrade'. Split 2026-11-01: the migration runner, changelog reader and the CI shape check are RV-101. This task wires them: call `ravdo.migrations.run(project, old, new)` and `ravdo.changelog.entries(text, old, new)` (contract in RV-101). If RV-101 has not merged yet, test against a minimal local stand-in that RV-101's merge replaces; do not implement them here.

## Out of scope
Publishing releases (the human decides when).

## Verification
e2e: install from a v0.1.0 fixture, upgrade to a local v0.1.1 with one migration, project files byte-identical, lock updated; local edit to a managed file is refused, then accepted with --force; --check changes nothing.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 Upgrade replaces .ravdo/ and the managed blocks and leaves every project file byte-identical
- [x] #2 Local edits to managed files are detected by hash and block the upgrade, listing the files; --force overrides
- [x] #3 Migrations newer than the installed version run once, in order; re-running upgrade is a no-op
- [x] #4 --check reports the available version and changes nothing; changelog entries are printed
- [x] #5 Self mode reports 'self-hosted' and exits 0
- [x] #6 e2e tests cover the paths above
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Claimed 2026-11-01 by coordinator. Provider/model/effort: claude/opus/medium.

Worker (feat/rv-4-upgrade): upgrade.py + dispatch/cli wiring, using RV-101's migrations, changelog and versions modules; e2e in tests/test_upgrade.py. Handoff: reports/rv-4-handoff.md.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Merged. ravdo upgrade with hash lock, migrations, changelog, --check and --force. See CIR-0020. Follow-up RV-103.
<!-- SECTION:FINAL_SUMMARY:END -->
