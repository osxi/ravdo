---
id: doc-cir-49
title: 'CIR-0049: RV-26 Release v0.1.0'
type: other
created_date: '2026-11-08'
---

# CIR-0049: RV-26 Release v0.1.0

Status: done 2026-11-08 · Tasks: RV-26 · Decisions: none · Commits: 74d711b, tag v0.1.0 (pushed)

**Scope / outcome.** ravdo v0.1.0 is tagged and pushed to origin with the human's go. VERSION 0.1.0, a CHANGELOG entry, the config shape snapshot moved to 0.1.0 (no key changes since 0.0.1, no migrations: this tag is the upgrade baseline), managed blocks re-rendered, README status updated (it still said upgrade was not built).

**Changes** (significant only). framework/VERSION, framework/CHANGELOG.md, framework/data/config_shape.json, README.md, AGENTS.md/CLAUDE.md blocks, tests/test_init_self.py.

**Verification** check --full green (44s) on the release commit. Fresh clone of main: check green (20s). Scratch install from that clone: `Install ravdo v0.1.0` commit, `version` 0.1.0, doctor clean, check names lint and test as not configured. Not verified: hosted CI for the pushed commits (private repo, no `gh` here).

**Deviations.** The release found a test that pinned 0.0.1 for a fake repo while `init --self` renders the running framework's version; the test now reads `init.version()`.

**Discoveries and limits.** There is no release playbook yet (integration.md says it is still to come); this CIR is the de facto checklist. On the local asdf setup, `python3` needs a version outside a `.tool-versions` directory.

**Follow-ups** (task ids). None filed.

## Implementation notes (worker)

Coordinator slice (claude opus); no worker, so no attempt telemetry (RV-123).

## Integration notes (coordinator)

CDR candidates: none.
