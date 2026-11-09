---
id: RV-2
title: '[INS-001] `ravdo init` installs ravdo into any directory'
status: Done
assignee:
  - '@rv2'
created_date: '2026-10-30 03:10'
updated_date: '2026-11-09 03:57'
labels:
  - P0
  - size-L
  - lane-install
milestone: m-3
dependencies:
  - RV-1
  - RV-28
  - RV-29
priority: high
type: feature
ordinal: 2000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
`ravdo init [dir]` (and install.sh) installs the framework into: a missing directory, an empty directory, a fresh `git init` with no commits, and an existing project with history.

## Why (user value)
One command takes a person from nothing, or from an existing codebase, to an agent-ready repo, without losing anything they already have.

## Scope
Copy framework/ to .ravdo/; write .ravdo/lock.json (version, source, source commit, file hashes); create ravdo.toml from answers/flags; apply managed blocks to AGENTS.md, CLAUDE.md, .gitignore (append when the file exists); scaffold charter, vision, lessons, backlog config, standing milestones, records dirs; seed the first tasks ([HU-001] Kickoff, plus [EN-001] Make check green for an existing project); make the install its own commit. Existing project: needs a clean tree unless --allow-dirty; never overwrite a file; keep an existing backlog/. Already installed: refuse and point at `ravdo upgrade`.

## Out of scope
Stack detection and the question flow (INS-002); presets (PRE-*); upgrade (INS-003).

## Verification
e2e tests (unittest, temp dirs) for all four directory cases plus: existing AGENTS.md is kept and gets the block, dirty tree refused, re-run refused, committed result passes `ravdo check` with the generic config.

## Risks / open questions
Windows is untested. The install commit must not include the user's unrelated changes with --allow-dirty (stage only ravdo's files).
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 Installs into a missing dir, an empty dir, a git-init'ed dir without commits, and an existing repo; each ends with one 'Install ravdo vX' commit containing only ravdo's files
- [x] #2 Never overwrites an existing file; AGENTS.md, CLAUDE.md and .gitignore get a managed block appended; an existing backlog/ is kept
- [x] #3 A dirty tree is refused unless --allow-dirty; a second init is refused with a pointer to upgrade
- [x] #4 .ravdo/lock.json records version, source, source commit and a hash per managed file
- [x] #5 The installed project passes `.ravdo/ravdo doctor` and `.ravdo/ravdo check`
- [x] #6 e2e tests cover every case above
- [x] #7 init asks which board backend to use (default backlog-md) and writes [board] backend and protocol = 1 to ravdo.toml; Backlog.md scaffolding comes from the chosen backend, not from init itself
- [x] #8 The project plugin directory (.ravdo-plugins/ by default) is created outside .ravdo/ and lock.json never lists project plugins as managed files; lock.json bytes are deterministic (sorted keys and paths, fixed indent, final newline, no timestamps, hashes over bytes), and installing twice from different directories gives identical bytes
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Worker (feat/rv-2-init): install.py (flow, temp-index install commit), lock.py (deterministic lock), init.scaffold_project shared with --self. e2e in tests/test_install.py (14 tests). Backend chosen with --board-backend or a prompt on a TTY; full question flow and unknown-name listing stay in RV-3. lock source is "local" (no checkout path, for privacy and identical bytes). A dirty AGENTS.md/CLAUDE.md/.gitignore is refused even with --allow-dirty. Seeding uses the backend create verb; a failure (no npx) is a warning. Handoff: reports/rv-2-handoff.md.
<!-- SECTION:NOTES:END -->
