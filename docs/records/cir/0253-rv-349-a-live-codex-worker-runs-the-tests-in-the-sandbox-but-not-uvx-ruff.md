---
id: doc-cir-253
title: 'CIR-0253: RV-349: a live Codex worker runs the tests in the sandbox, but not uvx ruff'
type: other
created_date: '2026-12-23'
---

# CIR-0253: RV-349: a live Codex worker runs the tests in the sandbox, but not uvx ruff

Status: done 2026-12-23 · Tasks: RV-349 · Decisions: none · Commits: none (no source changed)

**Scope / outcome.** One live Codex worker (gpt-6.1-sol, medium) ran under the forbid-only rules from RV-340. The rules and the sandbox work: the worker ran the tests, wrote its handoff and left git alone. In this repository `format`, `format_check` and `lint` do not run there.

**Verification.** In the sandbox: `.ravdo/ravdo test` `76 modules (fast, 4 jobs) in 95.8s: OK`. `format` exited 2 and `check --jobs 4` exited 1, both because uv could not write to its user tool directory (read-only file system). `check` runs format and lint first, so it skipped `test`, `leak` and `changelog`. Not verified: a Codex worker that edits files, and `check --full` in the sandbox.

**Discoveries and limits.**
- `UV_CACHE_DIR` in the worktree is not enough: `uvx` also writes to uv's tool directory. This affects this repository's own ruff commands, not projects with other tools.
- `.ravdo/ravdo backlog task` needs the network, because `npx` asks the npm registry. The worker asked for approval, and `worker approve` allowed that one command outside the sandbox. The guide now says to expect this.
- Codex showed its update prompt at launch. It was skipped, and `worker resume` delivered the task.

**Follow-ups** (task ids). None filed. The coordinator runs the check on a Codex worker's changes outside the sandbox in any case.
