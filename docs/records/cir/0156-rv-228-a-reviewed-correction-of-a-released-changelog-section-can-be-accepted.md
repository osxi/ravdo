---
id: doc-cir-156
title: 'CIR-0156: RV-228: a reviewed correction of a released changelog section can be accepted'
type: other
created_date: '2026-11-28'
---

# CIR-0156: RV-228: a reviewed correction of a released changelog section can be accepted

Worker: claude sonnet high (provider, model, effort).

Status: done 2026-11-28 · Tasks: RV-228 · Decisions: None (mechanism answered by the human in the task) · Commits: see branch feat/rv-228-accept-released-edit

**Scope / outcome.** After review, `.ravdo/ravdo changelog accept <version>` prints the lines that
differ from the release tag and records the section's hash in the tracked root file
`.ravdo-changelog.json`; `check` passes while the section matches it, and a later late entry fails.

**Changes** (significant only). New `changelog_accept.py`; `changelog_check.py` (`section_hash`,
`records`, `new_lines`; hashes built on `releases()`; the failure hint names the command);
`dispatch.py`, `cli.py`; tests (`AcceptTest`, an installed-project test); `checks.md`, README,
CONTRIBUTING, CHANGELOG.

**Verification** RED: 23 failures. GREEN: 12 related modules under `test --full`; worker
`check --jobs 4`: `All checks passed. (460s)`; coordinator `check --full`: `All checks passed.
(151s)`. Not verified: an accept on this repository's real changelog, downstream upgrade, non-Linux;
no human has judged the wording.

**Deviations.** The record sits in the project root, keyed by changelog path and version (beside
the changelog it would ship with `framework/`; `.ravdo/` is managed). The hash covers non-blank,
right-trimmed lines. Accept pins the whole section as it stands. An unusable record fails the step.
The worker ran RED and the first GREEN with `python3 -m unittest` directly, against the wrapper rule.

**Discoveries and limits.** A worker can run `changelog accept` under the `.ravdo/ravdo` allow rule
(RV-241, P2). The new built-in `changelog` command shadows a `ravdo-changelog` plugin.

**Follow-ups** (task ids). PRC-091 (RV-241), PRC-092 (RV-242), PRC-093 (RV-243).

## Implementation notes (worker)

Reachable through `.ravdo/ravdo changelog accept <version>` (README and `checks.md`).

## Integration notes (coordinator)

Merged with `worker finish`; `check --full` green; pushed. PRC-091 raised to P2 because it lets a
worker self-accept.
