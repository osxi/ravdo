---
id: doc-cir-162
title: 'CIR-0162: RV-240: the changelog guard reports a release heading hidden by a mispaired fence'
type: other
created_date: '2026-11-28'
---

# CIR-0162: RV-240: the changelog guard reports a release heading hidden by a mispaired fence

Worker: claude sonnet medium (provider, model, effort).

Status: done 2026-11-28 · Tasks: RV-240 · Decisions: None (candidate dismissed) · Commits:
4ba79c2, 96409d2

**Scope / outcome.** The changelog guard reports a tagged release heading hidden in a code fence
or HTML comment instead of silently skipping its section.

**Changes** (significant only). `changelog_check.hidden_releases()` used by `report()`; tests;
`checks.md`; CHANGELOG. `headings()` and `releases()` are unchanged.

**Verification** RED: 8 failures (exit 0, `headings are ok`). GREEN: 12 related modules under
`test --full`; worker `check --jobs 4`: `All checks passed. (288s)`; coordinator `check --full`:
`All checks passed. (293s)`. Not verified: a Markdown parser comparison, real downstream
changelogs, non-Linux.

**Deviations.** Fails rather than notes; a heading line anywhere in the tag's file counts.
Records index synced for CDR-0010 (the batch record commit had missed it).

**Discoveries and limits.** A deliberately commented-out released section now fails. A release
tagged with its heading hidden stays uncompared after the repair. `changelog accept` can still
record the section above a hidden heading; check keeps failing.

**Follow-ups** (task ids). RV-250 (PRC-097), RV-251 (PRC-098).

## Implementation notes (worker)

Reachable: `.ravdo/ravdo check` runs the guard in any project made by `ravdo init` or upgraded
to a release with this change; this repository runs it as the `changelog` job.

## Integration notes (coordinator)

Merged with `worker finish`; `check --full` green; pushed. CDR candidate (fail when a tagged
version has only hidden headings) dismissed: it extends CIR-0155's fail-closed choice for the
same guard; no new record.
