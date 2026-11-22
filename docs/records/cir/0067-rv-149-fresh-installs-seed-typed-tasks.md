---
id: doc-cir-67
title: 'CIR-0067: RV-149 Fresh installs seed typed tasks'
type: other
created_date: '2026-11-21'
---

# CIR-0067: RV-149 Fresh installs seed typed tasks

Status: done 2026-11-21 · Tasks: RV-149 · Decisions: none · Commits: 3472f50

**Scope / outcome.** A fresh `init` no longer leaves a board that warns on the first `ready`. The seeded kickoff is typed `human`, the seeded make-check-green task `chore`. The scaffolded Backlog.md config.yml lists the task types, and board `create` takes an optional `type` that the Backlog.md backend passes as `--type`.

**Changes** (significant only). framework/lib/ravdo/install.py (seed types), framework/lib/ravdo/backlog_md.py (`--type`), framework/templates/backlog-md/config.yml (`types`), framework/docs/process/plugins.md (create payload), tests/fixtures/fake-backlog (`--type`), tests/test_install.py (new test).

**Verification** The new test failed first (seeded kickoff had no `type:`) and then passed; ConfigLockAndTasksTest 5/5. check --full green (47s). Real Backlog.md 1.53.0 via npx in a scratch install of an existing repo: both seeds typed, `ready` prints no warning.

**Deviations.** AC #3 was narrowed. It asked that every bundled backend pass type through, covered by board conformance. The task shape has no `type` key and only Backlog.md types tasks, so flat-files and the CLI bridge ignore it, and plugins.md says so. Adding `type` to the shape would be a protocol change for every backend; not worth it for this bug.

**Discoveries and limits.** The `has no type` warning arrived with RV-89 before v0.1.0, and every fresh install has shown it since. The install tests use the fake Backlog CLI, which silently drops flags it does not know, so a real-CLI scratch install is the only check that a new flag works.

**Follow-ups** (task ids). None filed.

## Implementation notes (worker)

Coordinator slice (claude opus), found during RV-129; recorded with `telemetry coordinator RV-149`.

## Integration notes (coordinator)

CDR candidates: none.
