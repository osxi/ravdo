---
id: doc-cir-9
title: 'CIR-0009: RV-3: stack detection and install questions'
type: other
created_date: '2026-10-30'
---

# CIR-0009: RV-3: stack detection and install questions

Status: done 2026-10-30 · Tasks: RV-3 · Decisions: ADR-0006 · Commits: see the Merge RV-3 commit

**Scope / outcome.** Provider claude, model sonnet (standard tier), effort medium. `ravdo init` detects the stack from marker files and asks nine questions, each with a flag; `--yes` or a missing TTY accepts defaults. Answers go to ravdo.toml.

**Changes** (significant only). New init_questions.py (detection, prefix, one collect()); install.py gains the flags and writes every answer; unknown backends are refused with the discovered list.

**Verification** Worker: RED on missing module; check All checks passed (249 tests). Coordinator: `check --full --jobs 4` after the merge, All checks passed. Not verified: prompts on a real terminal; detection on real projects.

**Deviations.** Ambiguous markers: first in the task's order wins. PATH or explicit-path backends are still accepted.

**Discoveries and limits.** `agents` is recorded but does not yet change what is installed.

**Follow-ups** (task ids). RV-72, RV-73.

## Implementation notes (worker)

See the handoff summary.

## Integration notes (coordinator)

Merged with --no-ff, no conflicts; check --full green.
