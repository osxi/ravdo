---
id: RV-3
title: '[INS-002] Stack detection and the install questions'
status: Done
assignee:
  - '@claude'
created_date: '2026-10-30 03:10'
updated_date: '2026-11-09 03:57'
labels:
  - P1
  - size-M
  - lane-install
milestone: m-3
dependencies:
  - RV-2
priority: high
type: feature
ordinal: 3000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
init detects the stack from marker files and asks (or takes flags for) name, prefix, stack, kind, agents, push policy, spelling and licensing mode.

## Why (user value)
Sensible defaults mean most people press enter; flags make it scriptable.

## Scope
Markers: project.godot, Gemfile + config/application.rb, pyproject.toml, package.json, Cargo.toml, go.mod; prefix from the name's initials (2-4 letters, upper case); --yes accepts every default; flags --name --prefix --stack --kind --agents --push --spelling --license; non-interactive without a TTY.

## Out of scope
The preset contents (PRE-*).

## Verification
Unit tests for detection (fixtures per stack, ambiguous and empty cases) and for prefix derivation; a test that --yes with no TTY never blocks.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Detection picks the right stack for fixtures of each supported stack and falls back to generic
- [ ] #2 Prefix defaults to the name's initials and is validated (letters only, 2-4 characters)
- [ ] #3 Every question has a flag; --yes and a missing TTY accept defaults without prompting
- [ ] #4 Answers are written to ravdo.toml
- [ ] #5 The backend question has a flag (--board-backend) and a default, and an unknown backend name is rejected with the list of discovered backends
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Worker: claude sonnet, default effort (wave 2026-10-30)
<!-- SECTION:NOTES:END -->
