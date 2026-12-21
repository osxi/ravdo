---
id: doc-cir-229
title: 'CIR-0229: RV-313: shipped Claude worker settings ask for git status -v and short git letters after two flag letters'
type: other
created_date: '2026-12-21'
---

# CIR-0229: RV-313: shipped Claude worker settings ask for git status -v and short git letters after two flag letters

RV-313: shipped Claude worker settings ask for `git status -v` and short git letters after two
flag letters.

Status: done · Tasks: RV-313 · Decisions: CDR-0015 (applied, not changed); CDR-0028 (accepted)

**Scope / outcome.** `git status -v` and `git commit -aie -m x` prompt; `git commit -am x` does
not. Harmless `commit` clusters with two flag letters (`-qam x`, `-asm x`) now prompt too.

**Changes.** `claude-settings.json` (299 `ask` rules), `ClaudeSettingsGitTest`,
`worker-approvals.md`, CHANGELOG.

**Verification.** RED then GREEN in `test --full test_worker`; worker `check --jobs 4`:
`All checks passed. (425s)`. Headless live probes in `default` and `auto`, with a control run on
the old settings. Not verified: interactive pane, other versions.

**Discoveries and limits.** `add` and `status` clusters with three or more leading flag letters
stay unlisted.

**Follow-ups.** PRC-151 (RV-328).

## Implementation notes (worker)

## Integration notes (coordinator)

Merged by `worker finish` (0af0cc7): `check --full` `All checks passed. (608s)`, hosted CI passed. Worker claude sonnet high, first pass; one commit prompt approved `--once` (the `git commit *--verb*` rule read `--verbose` in the message text, as CDR-0027 accepts). The human accepted the 299-rule design before merge (CDR-0028). Not verified: interactive pane (RV-311), other versions, prompt latency.
