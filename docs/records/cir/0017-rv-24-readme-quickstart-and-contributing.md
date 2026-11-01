---
id: doc-cir-17
title: 'CIR-0017: RV-24: README quickstart and CONTRIBUTING'
type: other
created_date: '2026-11-01'
---

# CIR-0017: RV-24: README quickstart and CONTRIBUTING

Status: done 2026-11-01 · Tasks: RV-24 · Decisions: none · Commits: see the Merge RV-24 commit

Provider and model: claude sonnet medium.

**Scope / outcome.** README now covers what ravdo is, a one-minute install, kickoff, a wave, upgrade and an FAQ; CONTRIBUTING covers self mode, setup, TDD and the check gate, and running waves on this repo. RV-25 findings (not on PATH, entry points, first commands in order) are folded in.

**Changes.** README.md, CONTRIBUTING.md, tests/test_readme.py (every command in README and CONTRIBUTING code is a real built-in; quickstart order init, doctor, ready).

**Verification.** `check --full` green after the merge (119s). Not verified: worker launch and wave steps (no Herdr in the worker), interactive init prompts (no TTY).

**Deviations.** The Upgrade section says upgrade is not yet available (RV-4 and RV-101 pending). The clone URL is a placeholder until release.

**Discoveries and limits.** The test checks command names against `dispatch.BUILTINS` only, not subverbs.

**Follow-ups.** RV-99 (kickoff wording); update README Upgrade when RV-4 lands; fill the clone URL at RV-26.

## Integration notes (coordinator)

Merge conflicted only on the task file's updated_date; kept the worker's. Docs-only; the worker's handoff was read.
