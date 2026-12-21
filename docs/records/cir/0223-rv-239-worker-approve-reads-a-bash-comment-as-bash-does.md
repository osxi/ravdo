---
id: doc-cir-223
title: 'CIR-0223: RV-239: worker approve reads a bash comment as bash does'
type: other
created_date: '2026-12-20'
---

# CIR-0223: RV-239: worker approve reads a bash comment as bash does

Worker: claude sonnet high.

Status: done 2026-12-20 · Tasks: RV-239 · Decisions: CDR candidate (both readings must allow) ·
Commits: see branch feat/rv-239-bash-comment

**Scope / outcome.** With allow rule `python3 *`, `python3 #x`, allowed before, now escalates.
`git commit # -m x` (bash opens the editor) escalates too. `git status # check` stays allowed.

**Changes** (significant only). `approvals.py`: `comment_start()` and a second judgment of the
text before the comment. Tests, `worker-approvals.md`, CHANGELOG.

**Verification** RED: 16 failures (12 show the bug). GREEN: approvals suites and `test_worker` under
`test --full`; worker `check --jobs 4`: `All checks passed. (575s)` after one time-budget failure.
Seeded differential against bash 5.2.37: 4000 lines, 0 differences (174 with the check disabled).
Not verified: a live approval prompt, older bash, macOS.

**Deviations.** Escalate-only; `cat notes.txt >#x` now escalates.

**Discoveries and limits.** A comment with an unbalanced quote still escalates as syntax the
policy cannot judge. Comment words are still judged.

**Follow-ups** (task ids). PRC-145 (id to be assigned).

## Implementation notes (worker)

## Integration notes (coordinator)
