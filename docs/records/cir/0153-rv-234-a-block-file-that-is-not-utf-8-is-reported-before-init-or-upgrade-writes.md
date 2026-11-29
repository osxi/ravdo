---
id: doc-cir-153
title: 'CIR-0153: RV-234: a block file that is not UTF-8 is reported before init or upgrade writes'
type: other
created_date: '2026-11-28'
---

# CIR-0153: RV-234: a block file that is not UTF-8 is reported before init or upgrade writes

Worker: claude sonnet medium (provider, model, effort).

Status: done 2026-11-28 · Tasks: RV-234 · Decisions: None · Commits: 94ceb5d

**Scope / outcome.** A non-UTF-8 `AGENTS.md`, `CLAUDE.md` or `.gitignore` that `init`,
`init --self` or `upgrade` would read is named (`ravdo: not UTF-8: <files>; save as UTF-8 and run
again (nothing was written)`), exit 1, before any write. Before, upgrade crashed after replacing
`.ravdo/` and left no lock.

**Changes** (significant only). `init.utf8_problem` and `init.init_block_files`; the check runs in
`install.install` before `mkdir`, in `init_self` before the symlink, and in `upgrade.apply` before
`.ravdo/` is replaced; CHANGELOG; tests in `test_install`, `test_upgrade`, `test_init_self`.

**Verification** RED: 9 failures and 1 error ending in `UnicodeDecodeError`. GREEN: 5 modules under
`test --full`; worker `check --jobs 4`: `All checks passed. (432s)`; real CLI `init` beside a
Latin-1 `AGENTS.md` refused and left the folder unchanged; coordinator `check --full`:
`All checks passed. (158s)`. Not verified: interactive init, Windows, upgrade fetched by URL.

**Deviations.** `init` checks `CLAUDE.md` only when the agents include claude. `upgrade` always
checks all three. A no-op upgrade and `upgrade --check` do not report. `.gitattributes` is bytes and
not checked. Interactive init reports after the questions.

**Discoveries and limits.** Upgrade also refuses a codex-only project's non-UTF-8 `CLAUDE.md` that
has no block; a directory or unreadable file at a block path still raises.

**Follow-ups** (task ids). CORE-084 (RV-236), CORE-085 (RV-237).

## Implementation notes (worker)

Reachable through normal `init` and `upgrade`.

## Integration notes (coordinator)

Merged with `worker finish`; `check --full` green; pushed.
