---
id: doc-cir-128
title: 'CIR-0128: RV-187: init and upgrade ship the changelog union rule'
type: other
created_date: '2026-11-26'
---

# CIR-0128: RV-187: init and upgrade ship the changelog union rule

Worker: claude sonnet medium (provider, model, effort).

Status: done 2026-11-26 · Tasks: RV-187 · Decisions: none (CDR candidates in the handoff) · Commits: c92b032 on feat/rv-187-gitattributes-union

**Scope / outcome.** `init` and `upgrade` ship a managed `.gitattributes` block with `merge=union` on `[project] changelog` (default `CHANGELOG.md`, `""` opts out), placed above existing rules so they win.

**Changes** (significant only). New `gitattributes.py`; `init.apply_blocks`; `install.BLOCK_FILES`; doctor optional key; this repo's `.gitattributes` and `ravdo.toml`; README, CHANGELOG, `tests/test_gitattributes.py`.

**Verification.** RED: 26 failures, 1 error (`--sync-agents` test added later, no RED). 10 related modules `test --full` OK on c92b032; `check --jobs 4`: All checks passed. (282s). Not verified: downstream `worker finish`, tagged-release upgrade, non-Linux git. Coordinator `worker finish`: check --full green.

**Deviations.** Optional key outside `DEFAULTS`; block at the top, anchored pattern; `init --allow-dirty` now refuses a dirty `.gitattributes`; no init flag or preset support.

**Discoveries and limits.** A plain `upgrade` at the same version applies nothing; union keeps both sides of overlapping edits anywhere in the file.

**Follow-ups** (task ids). RV-202 (PRC-074: init takes the changelog path), RV-203 (CORE-079: managed block updates keep CRLF). RV-133 should also cover `project.changelog`.

## Implementation notes (worker)
Reachable from a fresh start: `ravdo init` and `ravdo upgrade` write the block.

## Integration notes (coordinator)
CDR candidates dismissed: (1) the optional `[project] changelog` key follows the existing `OPTIONAL_KEYS` pattern for keys read with their own default (no shape change, no migration); (2) the block at the top and (3) the anchored pattern with warn-on-bad-input are implementation choices inside the task, each covered by a test. No review-debt.
