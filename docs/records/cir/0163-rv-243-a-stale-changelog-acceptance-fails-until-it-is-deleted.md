---
id: doc-cir-163
title: 'CIR-0163: RV-243: a stale changelog acceptance fails until it is deleted'
type: other
created_date: '2026-11-28'
---

# CIR-0163: RV-243: a stale changelog acceptance fails until it is deleted

Worker: claude sonnet medium.

Status: done 2026-11-28 · Tasks: RV-243 · Decisions: None (candidate dismissed) · Commits: d1d5e26

**Scope / outcome.** The changelog guard fails when `.ravdo-changelog.json` keeps an entry for a
tagged section with no line its tag lacks, so an old correction cannot return unnoticed.

**Changes** (significant only). `changelog_check.release_problems()` and `report()`; tests;
`checks.md`; README; CHANGELOG.

**Verification** RED: 4 failing tests (exit 0 where 1 was expected). GREEN: 12 related modules
under `test --full`; worker `check --jobs 4`: `All checks passed. (395s)`. Not verified:
`check --full`, a downstream upgrade, non-Linux.

**Deviations.** Reports and fails, never removes; silent while headings fail; hand edit as the
remedy.

**Discoveries and limits.** Entries for versions no longer in the changelog, without a holding tag
or under another changelog path are not judged.

**Follow-ups** (task ids). RV-252 (PRC-099), RV-253 (PRC-100).

## Implementation notes (worker)

Reachable: `.ravdo/ravdo check` runs the guard in a project made by `ravdo init` or upgraded to a
release with this change; this repository runs it as the `changelog` job. The state arises after
`changelog accept` and a later return to the released text.

## Integration notes (coordinator)

Merged with `worker finish`; `check --full` green (coordinator); pushed. CDR candidate (an old acceptance entry fails until deleted by hand) dismissed: same fail-closed choice as CIR-0155 and CIR-0162 for this guard; no new record.
