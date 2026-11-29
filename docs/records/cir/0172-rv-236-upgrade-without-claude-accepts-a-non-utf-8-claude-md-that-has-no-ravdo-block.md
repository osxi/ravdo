---
id: doc-cir-172
title: 'CIR-0172: RV-236: upgrade without claude accepts a non-UTF-8 CLAUDE.md that has no ravdo block'
type: other
created_date: '2026-11-28'
---

# CIR-0172: RV-236: upgrade without claude accepts a non-UTF-8 CLAUDE.md that has no ravdo block

Worker: claude sonnet medium.

Status: done 2026-11-28 · Tasks: RV-236 · Decisions: None · Commits: 15f4d7b

**Scope / outcome.** In a project whose agents do not include claude, `upgrade` (also
`--sync-agents`) no longer refuses a non-UTF-8 `CLAUDE.md` without a ravdo begin marker and leaves
it byte-identical. Before, it was refused although upgrade had nothing to change in it.

**Changes** (significant only). `upgrade.block_files` selects the preflight files;
`blocks.remove` does not decode a file without the begin marker; CHANGELOG; tests in
`test_upgrade` and `test_blocks`.

**Verification.** RED: 2 failures and 1 `UnicodeDecodeError`. GREEN: 4 modules under
`test --full`; worker `check --jobs 4`: `All checks passed. (335s)`. coordinator `check --full`: `All checks passed. (337s)`. Not verified: Windows, macOS,
URL fetch.

**Deviations.** The begin marker alone counts, found also in UTF-16 or UTF-32 text; a marked or
unreadable `CLAUDE.md` is still refused. Supersedes CIR-0153's "upgrade always checks all three"
for projects without claude.

**Discoveries and limits.** A symlinked `CLAUDE.md` pointing at `AGENTS.md` costs a codex-only
project its `AGENTS.md` block on upgrade; docs budget still fails on a non-UTF-8 `CLAUDE.md`.

**Follow-ups** (task ids). RV-267 (INS-028, P2), RV-268 (CORE-087).

## Implementation notes (worker)

Yes: a normal `.ravdo/ravdo upgrade` of an installed project whose `[project] agents` omits
claude. No setup or configuration is needed.

## Integration notes (coordinator)

Merged with `worker finish`; `check --full` green (337s); pushed. No CDR candidate. RV-267 is an older bug the worker found: a codex-only upgrade drops the AGENTS.md block when CLAUDE.md links to it.
