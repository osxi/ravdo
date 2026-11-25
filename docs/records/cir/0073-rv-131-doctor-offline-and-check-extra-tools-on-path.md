---
id: doc-cir-73
title: 'CIR-0073: RV-131 doctor --offline and check.extra tools on PATH'
type: other
created_date: '2026-11-24'
---

# CIR-0073: RV-131 doctor --offline and check.extra tools on PATH

Status: done 2026-11-24 · Tasks: RV-131 · Decisions: none · Commits: f21e7e6, 756fdb7

**Scope / outcome.** `doctor --offline` skips the newer-release check, which could wait up to 10s offline, and prints everything else unchanged. Doctor also reports each `[check.extra]` command's executable: a missing one prints `missing check.extra.<name>` and does not fail doctor.

**Changes** (significant only). framework/lib/ravdo/doctor.py (argparse `--offline`, check.extra lines), framework/lib/ravdo/dispatch.py (forwards doctor's args; cli.py untouched), tests/test_doctor_checks.py, README.md.

**Verification** Tests assert that offline output equals online output minus the release line, that no release subprocess runs, and cover missing, present and empty extra commands. The worker's own check could not pass: its Codex shell had no ruff or npx. The coordinator ran `check --jobs 4` in the worktree with the asdf PATH; one E501 line in the new test failed lint, and the coordinator fixed it with `format` (756fdb7). Coordinator `worker finish` `check --full`: All checks passed (102s).

**Deviations.** The handoff lacks HANDOFF COMPLETE, because the worker's gate never ran green in its environment. The worker read the task file directly because npx was missing.

**Discoveries and limits.** Codex sessions keep the shell environment they started with, so a PATH fix in ~/.profile reaches only new Codex sessions.

**Follow-ups** (task ids). None.

## Implementation notes (worker)

Worker: codex gpt-6.1-sol effort medium; lint fix by the coordinator (wave 2026-11-24).

## Integration notes (coordinator)

CDR candidates: none. Reachable: yes, `ravdo doctor --offline` and plain `doctor` in any project with [check.extra].
