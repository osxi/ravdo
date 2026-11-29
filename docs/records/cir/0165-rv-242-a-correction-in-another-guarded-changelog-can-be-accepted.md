---
id: doc-cir-165
title: 'CIR-0165: RV-242: a correction in another guarded changelog can be accepted'
type: other
created_date: '2026-11-28'
---

# CIR-0165: RV-242: a correction in another guarded changelog can be accepted

Worker: claude sonnet medium.

Status: done 2026-11-28 · Tasks: RV-242 · Decisions: None (candidate dismissed) ·
Commits: d75d4ab

**Scope / outcome.** `.ravdo/ravdo changelog accept <version> --file <path>` records a reviewed
correction in a file that a `changelog_check.py <path>` job guards; the failing job prints it.

**Changes** (significant only). `changelog_accept.py` (`--file`, `project_path()`);
`changelog_check.py` (the hint); tests; `checks.md`, README, CONTRIBUTING, CHANGELOG.

**Verification** RED: 23 failures. GREEN: 12 related modules under `test --full`; worker
`check --jobs 4`: `All checks passed. (397s)`. Not verified: `check --full`, a downstream upgrade,
non-Linux.

**Deviations.** Path from the project root; no list of guarded files.

**Discoveries and limits.** The key matches only when the script runs in the project root; from a
subdirectory the printed path is relative to it, and `accept` would read the root's file of that
name or refuse. RV-241 must cover the `--file` form.

**Follow-ups** (task ids). RV-256 (PRC-103), RV-257 (PRC-104).

## Implementation notes (worker)

Reachable in a project made by `ravdo init`, or upgraded to a release with this change: add a
`[check.extra]` job running `.ravdo/lib/ravdo/changelog_check.py <path>`, and when it fails on a
reviewed correction run the printed command. Covered by the installed-project test; documented in
`checks.md` and README.

## Integration notes (coordinator)

Merged with `worker finish`; `check --full` green (coordinator); pushed. CDR candidate (`--file` per command, no list of guarded files) dismissed: a routine CLI shape over the path the guard already takes. Follow-up ids renumbered (PRC-101/102 taken by RV-254/255). RV-241 must also escalate `changelog accept --file`.
