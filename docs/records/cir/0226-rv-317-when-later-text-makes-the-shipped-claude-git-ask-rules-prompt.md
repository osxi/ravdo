---
id: doc-cir-226
title: 'CIR-0226: RV-317: when later text makes the shipped Claude git ask rules prompt'
type: other
created_date: '2026-12-21'
---

# CIR-0226: RV-317: when later text makes the shipped Claude git ask rules prompt

RV-317: when later text makes the shipped Claude git ask rules prompt.

Status: done · Tasks: RV-317 · Decisions: CDR-0015, CDR-0024 (unchanged); CDR-0027 (proposed)

**Scope / outcome.** Live probes showed Claude Code 2.1.353 applies the git ask rules to each command of a line, without a quoted heredoc body, so the task's line is not held by them. Settings unchanged; the limit is documented.

**Changes.** `worker-approvals.md`, one test in `test_worker.py`, CHANGELOG.

**Verification** worker `check --jobs 4`: `All checks passed. (490s)`; `test --full test_worker` OK. Headless probes in `default`, `acceptEdits` and `auto`. Not verified: interactive pane, other versions.

**Discoveries and limits.** Some lines (`${…}`, `$'…'`, `{ …; }`) are matched whole. `default` mode holds any redirect to a file.

**Follow-ups.** PRC-146 (RV-323, needs a decision).

## Implementation notes (worker)

## Integration notes (coordinator)

Merged by `worker finish` (7df70cc): `check --full` green, hosted CI passed. Worker claude sonnet high, first pass. No settings change: criterion #1 met in `auto` and `acceptEdits`, where workers run; `default` mode holds any redirect, which no ask rule can change. RED not captured (Claude Code behavior). Not verified: interactive pane (RV-311), other versions. CDR-0027 proposed; RV-317 carries review-debt.
