---
id: doc-cir-8
title: 'CIR-0008: RV-42: brief views'
type: other
created_date: '2026-10-30'
---

# CIR-0008: RV-42: brief views

Status: done 2026-10-30 · Tasks: RV-42 · Decisions: none · Commits: see the Merge RV-42 commit

**Scope / outcome.** Provider claude, model sonnet (standard tier), effort medium. `ravdo handoff <file>` digests the five handoff sections and flags a missing or non-final HANDOFF COMPLETE; `ready --brief` and a new `tasks [--brief]` print one line per task.

**Changes** (significant only). New brief.py; board.py gets `ready --brief`; dispatch and cli.py only register commands; worker-contract.md names the headings the digest relies on.

**Verification** Worker: RED on missing module; check All checks passed (239 tests). Coordinator: `check --full --jobs 4` after the merge, All checks passed. Not verified: handoffs from other tools.

**Deviations.** Added the `tasks` command because no list command existed. `ready --brief` omits non-ready lines.

**Discoveries and limits.** ruff was not installed on the host; workers and the coordinator use a venv from requirements-dev.txt.

**Follow-ups** (task ids). None.

## Implementation notes (worker)

See the handoff summary.

## Integration notes (coordinator)

Merged with --no-ff, no conflicts; check --full green.
