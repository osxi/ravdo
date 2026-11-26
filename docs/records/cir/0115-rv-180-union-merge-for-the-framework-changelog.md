---
id: doc-cir-115
title: 'CIR-0115: RV-180: union merge for the framework CHANGELOG'
type: other
created_date: '2026-11-26'
---

# CIR-0115: RV-180: union merge for the framework CHANGELOG

Worker: claude haiku medium (provider, model, effort).

Status: done 2026-11-26 · Tasks: RV-180 · Decisions: none (CDR candidate in the handoff) · Commits: 5394109 on feat/rv-180-changelog-union

**Scope / outcome.** A repo-root `.gitattributes` sets `merge=union` on `framework/CHANGELOG.md`, so two branches that each add an Unreleased entry merge with no conflict and keep both entries. Scaffold has no CHANGELOG. Downstream projects do not get the rule yet (PRC-067).

**Changes.** `.gitattributes` (new), `tests/test_changelog_merge.py` (new, 2 tests).

**Verification.** RED: the second `git merge --no-ff` conflicted on CHANGELOG.md. GREEN: both tests pass under fast and `--full`; fast `check --jobs 4`: All checks passed.

**Deviations.** Downstream rule not shipped; no CHANGELOG line added.

**Follow-ups.** RV-180 follow-ups PRC-067 and PRC-068 (to be filed by the coordinator).

## Implementation notes (worker)

## Integration notes (coordinator)
