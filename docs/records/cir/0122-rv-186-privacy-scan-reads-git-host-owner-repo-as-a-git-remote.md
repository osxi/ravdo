---
id: doc-cir-122
title: 'CIR-0122: RV-186: privacy scan reads git@host:owner/repo as a git remote'
type: other
created_date: '2026-11-26'
---

# CIR-0122: RV-186: privacy scan reads git@host:owner/repo as a git remote

Worker: claude sonnet medium (provider, model, effort).

Status: done 2026-11-26 · Tasks: RV-186 · Decisions: CDR-0008 · Commits: 71e70c3

**Scope / outcome.** RV-186: the privacy scan reads an SSH git remote as a remote, not an email, and
the Rails preset drops its privacy skip. Supersedes CDR-0008 part (1) once the candidate is
accepted.

**Changes.** `privacy_scan.allowed_email` with the remote rule; every email match on a line is
checked; `rails.toml` privacy table removed; presets doc, CHANGELOG and tests.

**Verification.** RED: both changed modules failed under `test --full`. GREEN: 11 related modules
full OK. Final fast `check --jobs 4`: `All checks passed. (370s)`. Real fresh Rails 8.1.4.1 app on
Ruby 4.0.10: check passed with no privacy key; a planted address in the Kamal sample failed it. Not
verified: macOS, upgrade of an existing Rails install, `check --full`.

**Deviations.** Remote form needs `owner/repo` or a closing quote; stricter multi-address checking.

**Discoveries and limits.** The stock sample holds only the bare remote prefix, so an
owner/repo-only rule would not cover it. The scan previously looked at only the first address on a
line.

**Follow-ups.** CORE-076, CORE-077 (to be filed by the coordinator).

## Implementation notes (worker)

## Integration notes (coordinator)
