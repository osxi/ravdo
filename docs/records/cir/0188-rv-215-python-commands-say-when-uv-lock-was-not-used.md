---
id: doc-cir-188
title: 'CIR-0188: RV-215: Python commands say when uv.lock was not used'
type: other
created_date: '2026-12-05'
---

# CIR-0188: RV-215: Python commands say when uv.lock was not used

Worker: claude sonnet medium.

Status: done 2026-12-05 · Tasks: RV-215 · Decisions: none · Commits: 5d664aa

**Scope / outcome.** With a `uv.lock` but no uv on PATH, the `python` preset's `test`, `lint`, `format`, `run` and `shot` say on stderr that `uv.lock` was not used; before, they ran the tool silently. Exit status is the tool's.

**Changes** (significant only). `python-tool`: one stderr note. Tests, `presets.md`, CHANGELOG.

**Verification** RED: 5 subtest failures (one per command). Worker `check --jobs 4`: `All checks passed. (341s)`. Not verified: a real machine without uv (tests use stubbed tools on a restricted PATH).

**Deviations.** The note also prints when lint or format is skipped for lack of ruff config. `PYTHON_TOOL_DRY=1` assumes uv and prints no note.

**Discoveries and limits.** None.

**Follow-ups** (task ids). None.

## Implementation notes (worker)

Reachable: any Python-preset project with a `uv.lock` and no uv sees it through `ravdo test|lint|format|run|shot`.

## Integration notes (coordinator)

Merged with `worker finish`; `check --full` green (582s); pushed. Hosted CI passed. Approved by the human as part of batch 9 (wave 1). CDR candidates: none.
