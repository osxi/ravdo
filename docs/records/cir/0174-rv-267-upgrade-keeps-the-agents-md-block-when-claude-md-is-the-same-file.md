---
id: doc-cir-174
title: 'CIR-0174: RV-267: upgrade keeps the AGENTS.md block when CLAUDE.md is the same file'
type: other
created_date: '2026-11-29'
---

# CIR-0174: RV-267: upgrade keeps the AGENTS.md block when CLAUDE.md is the same file

Worker: claude sonnet medium.

Status: done 2026-11-29 · Tasks: RV-267 · Decisions: None · Commits: f97b352

**Scope / outcome.** In a project whose agents do not include claude, `upgrade` (also
`--sync-agents`) leaves a `CLAUDE.md` that is the same file as `AGENTS.md` alone, so `AGENTS.md`
keeps its ravdo block. Before, upgrade removed the block through the link, and deleted the link
instead when nothing but the block was in the file.

**Changes** (significant only). `upgrade.drop_claude_block` skips a same-file `CLAUDE.md`;
CHANGELOG; README; `LinkedClaudeMdTest` in `test_upgrade`.

**Verification.** RED: 4 failures. GREEN: 3 modules under `test --full`; worker `check --jobs 4`:
`All checks passed. (390s)`. Hard link checked once by hand. Not verified: Windows, macOS, URL
fetch.

**Deviations.** Covers either link direction and hard links. Links to other files are unchanged.

**Discoveries and limits.** With claude enabled, the same link makes `apply_blocks` replace the
agents block with the claude block (seen with `init` and `--sync-agents`).

**Follow-ups** (task ids). RV-271 (INS-029, P2).

## Implementation notes (worker)

Reachable by a normal `.ravdo/ravdo upgrade` (or `--sync-agents`) to a release holding this change, in a project whose agents omit claude. No setup needed.

## Integration notes (coordinator)

Merged with `worker finish`; `check --full` green (287s); pushed. Hosted CI passed. No CDR candidate. RV-271 is the same link in a project with claude, where `apply_blocks` writes the claude block over the agents block.
