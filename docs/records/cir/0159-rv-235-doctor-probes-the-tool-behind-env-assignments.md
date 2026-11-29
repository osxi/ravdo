---
id: doc-cir-159
title: 'CIR-0159: RV-235: doctor probes the tool behind env assignments'
type: other
created_date: '2026-11-28'
---

# CIR-0159: RV-235: doctor probes the tool behind env assignments

Worker: codex gpt-6.1-sol medium (provider, model, effort).

Status: done 2026-11-28 · Tasks: RV-235 · Decisions: None · Commits: see branch feat/rv-235-doctor-env-prefix

**Scope / outcome.** For a `[commands]` or `[check.extra]` entry such as
`env UV_CACHE_DIR=.uv-cache uvx ...`, doctor probes `uvx`, not `env`, so a missing uvx is reported.

**Changes** (significant only). `doctor_checks.command_tool()` (shlex, unwraps assignments after
`env`; env options, malformed quoting or no wrapped tool keep the `env` probe); `doctor.py` uses
it in both loops; tests; CHANGELOG.

**Verification** RED: 8 subtest failures (probe named env). GREEN: 3 related modules under
`test --full`; live `doctor` names uvx; worker `check --jobs 4`: `All checks passed. (232s)`;
coordinator `check --full`: `All checks passed. (330s)`. Not verified: other platforms.

**Deviations.** Only a plain `env` assignment prefix is unwrapped.

**Discoveries and limits.** A bare `NAME=value tool` prefix without `env` still probes the
assignment word (coordinator, RV-248).

**Follow-ups** (task ids). CORE-086 (RV-248).

## Implementation notes (worker)

Reachable through normal `doctor`.

## Integration notes (coordinator)

Merged with `worker finish`; `check --full` green; pushed.
