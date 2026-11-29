---
id: doc-cir-178
title: 'CIR-0178: RV-252: an acceptance entry for a version the changelog no longer has is reported'
type: other
created_date: '2026-11-29'
---

# CIR-0178: RV-252: an acceptance entry for a version the changelog no longer has is reported

Worker: claude sonnet medium.

Status: done 2026-11-29 · Tasks: RV-252 · Decisions: None · Commits: 39cab55, 43fee07

**Scope / outcome.** The changelog guard fails on a `.ravdo-changelog.json` entry whose version
has no section in that changelog and names it; hidden or malformed headings get their line named
instead of delete advice.

**Changes** (significant only). `changelog_check.leftover_entries()` and `unread_heading()`;
tests; `checks.md`, README, CHANGELOG.

**Verification** RED: 30 failures. GREEN: 9 related modules under `test --full`; worker
`check --jobs 4`: `All checks passed. (369s)`. Not verified: `check --full`, a downstream upgrade,
non-Linux.

**Deviations.** No tag needed; silent while headings fail; hidden or malformed headings fail.

**Discoveries and limits.** A malformed tagged heading under Unreleased with no record entry
still passes. Mistyped numbers and some heading shapes still get the delete advice.

**Follow-ups** (task ids). RV-273 (PRC-114, P3).

## Implementation notes (worker)

Reachable: `.ravdo/ravdo check` runs the guard in a project made by `ravdo init` or upgraded to a release with this change.

## Integration notes (coordinator)

Merged with `worker finish`; `check --full` green (373s); pushed. Hosted CI passed. CDR candidate dismissed: leftover entries failing is in the human's batch 8 approval, and failing on a heading the guard cannot read follows CIR-0155, CIR-0162 and CIR-0163.
