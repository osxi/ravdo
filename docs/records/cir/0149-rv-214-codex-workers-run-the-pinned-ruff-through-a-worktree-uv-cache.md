---
id: doc-cir-149
title: 'CIR-0149: RV-214: Codex workers run the pinned ruff through a worktree uv cache'
type: other
created_date: '2026-11-28'
---

# CIR-0149: RV-214: Codex workers run the pinned ruff through a worktree uv cache

Worker: codex gpt-6.1-sol medium (provider, model, effort).

Status: done 2026-11-28 · Tasks: RV-214 · Decisions: CIR-0137 (tool pinning) · Commits: ed076ee

**Scope / outcome.** Codex workers run this repository's pinned ruff with uv's cache inside their
writable worktree. A live lint in a Codex worker downloaded the tool and exited zero with no
manual approval.

**Changes** (significant only). `ravdo.toml` setup, format and lint run
`env UV_CACHE_DIR=.uv-cache uvx ruff@0.14.3`; `.gitignore` ignores `/.uv-cache/`;
`tests/test_setup.py` checks all three override an inherited outside cache; CONTRIBUTING and
CHANGELOG.

**Verification** RED then GREEN in `test_setup --full`. Live lint in the Codex sandbox: exit 0.
Fast check: one run timed out at 900s while three workers checked at once; the final run passed,
`All checks passed. (139s)`. Not verified: a full `test --full` in the worktree, other OSes.

**Deviations.** The cache is set through `env` in the command strings; no framework or user
configuration changed (the human's in-repo rule).

**Discoveries and limits.** `doctor` probes `env` instead of `uvx`, so it no longer reports a
missing `uvx`. Each new worktree downloads ruff once and needs the network for that.

**Follow-ups** (task ids). CORE-083 (RV-235).

## Implementation notes (worker)
Reachable from a fresh start: `lint` and `format` create the ignored cache on first use.

## Integration notes (coordinator)
Merged with worker finish; check --full green (127s), first pass. Mid-run the worker sat at a
Codex prompt to send Ctrl-C to its own hung `test_install` run. `worker approve --once` refuses
a prompt with no parsed command, so the coordinator answered the pane with `herdr agent
send-keys` (human-approved). The hang matched three concurrent checks and did not recur. The
worker's follow-up id CORE-081 was taken (RV-233), so it was filed as CORE-083. Reachable: yes.
