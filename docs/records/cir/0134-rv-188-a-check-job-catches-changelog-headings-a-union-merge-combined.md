---
id: doc-cir-134
title: 'CIR-0134: RV-188: a check job catches changelog headings a union merge combined'
type: other
created_date: '2026-11-26'
---

# CIR-0134: RV-188: a check job catches changelog headings a union merge combined

**Scope / outcome.** A `changelog` check job fails when a union merge leaves
`framework/CHANGELOG.md` with a second Unreleased heading, an Unreleased heading below another
section, or a heading glued to the text above it.

**Changes.** New `changelog_check.py` and tests; `[check.extra] changelog`; CONTRIBUTING.

**Verification.** Worker: claude sonnet high. RED 20 failures (job missing); 7 related modules `test --full` OK; fast
`check --jobs 4`: All checks passed (298s); 73 historical changelog revisions pass.

**Deviations.** Two rules beyond the duplicate count, because a rename leaves one Unreleased
heading; repo-only job; no CHANGELOG entry.

**Discoveries and limits.** The job reads headings only. It passes a merge that looks normal: a
fresh Unreleased heading above the new version, or an entry at the section end, can put a slice
entry in the released section. A slice entry that ends in a blank line, merged before a rename,
also passes (its entry stays under Unreleased).

**Follow-ups.** RV-211 (PRC-077: ship the guard downstream), RV-212 (PRC-078: an entry in a released section), RV-213 (DOC-002).

## Implementation notes (worker)
Reachable from a fresh start in this repo: `check` runs the `changelog` job. Downstream projects get it with RV-211.

## Integration notes (coordinator)
Matches the human's choice (a check job). The order and blank-line rules beyond the count are needed to meet AC #1 (shown by the worker's probes); accepted. CDR candidates: none. Merged by hand (the human's uncommitted Groma edits); check --full green (361s), changelog job ok.
