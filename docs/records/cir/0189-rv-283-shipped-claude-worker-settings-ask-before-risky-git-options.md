---
id: doc-cir-189
title: 'CIR-0189: RV-283: shipped Claude worker settings ask before risky git options'
type: other
created_date: '2026-12-05'
---

# CIR-0189: RV-283: shipped Claude worker settings ask before risky git options

Worker: claude sonnet high.

Status: done 2026-12-05 · Tasks: RV-283 · Decisions: CDR-0015 (applied, not changed) · Commits: 36867bf

**Scope / outcome.** The shipped Claude worker settings ask before the long git options `worker approve` escalates, so `git commit -m x --amend` prompts and reaches `worker approve`; before, the `git commit` allow rule ran it unasked.

**Changes** (significant only). `claude-settings.json`: 25 `ask` rules (`git commit`, `git add`, `git diff|log|show` long options). Tests (`ClaudeSettingsGitTest`), `worker-approvals.md`, CHANGELOG.

**Verification** RED: 1 failure, then OK. `test --full` of 4 modules OK; worker `check --jobs 4`: `All checks passed. (518s)`. Coordinator live run, headless Claude (haiku, `--permission-mode default`) in a scratch repo: with main's settings `git commit -m x --amend` ran unasked; with the branch's settings it was held for approval (reported as a permission denial) while `git commit -m y` ran. Not verified: an interactive pane, macOS, zsh, other git versions.

**Deviations.** Long options only; short letters and clusters (`-e`, `-ae`, `-f`, `-p`) are documented as not matched. Prefix patterns mirror git's abbreviations, so a few harmless lines prompt (`--verbose`, a message containing `--am`).

**Discoveries and limits.** The list can drift from the policy's `GIT_LONG`; a running worker keeps its old settings.

**Follow-ups** (task ids). RV-288 (PRC-127, P3).

## Implementation notes (worker)

Reachable: `worker launch` copies the file to `.claude/settings.local.json` for new workers; installed projects get it with a release and `upgrade`.

## Integration notes (coordinator)

Merged with `worker finish`; `check --full` green; pushed. Hosted CI passed. The criterion's live evidence comes from the coordinator run above; the worker's live-verify follow-up was dropped as covered, and its other follow-up renumbered PRC-126 to PRC-127 (collision). CDR candidate folded here: it applies CDR-0015 at the settings layer, no new decision.
