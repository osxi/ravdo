---
id: doc-cir-196
title: 'CIR-0196: RV-265: a live Claude worker prompts before changelog accept'
type: other
created_date: '2026-12-06'
---

# CIR-0196: RV-265: a live Claude worker prompts before changelog accept

Worker: claude sonnet medium.

Status: done 2026-12-06 · Tasks: RV-265 · Decisions: none · Commits: none (evidence only)

**Scope / outcome.** A Claude worker with the shipped settings is seen to prompt before `.ravdo/ravdo changelog accept`, even in auto mode, and `worker approve` escalates that prompt.

**Changes** (significant only). None; no repository file changed.

**Verification** Worker: headless Claude (haiku, `--permission-mode default`) in a scratch repo with a stub `.ravdo/ravdo` and the shipped settings: the command was held (a permission denial) and the stub never ran; control with the `ask` list emptied: the stub ran. Coordinator pane capture (Claude Code 2.1.337, haiku, auto mode, started by `herdr agent start` in a detached ravdo worktree with `framework/worker/claude-settings.json` as `.claude/settings.local.json`): the pane showed `Rule Bash(.ravdo/ravdo changelog:*) from project local settings overrides auto mode.` and `Do you want to proceed? 1. Yes 2. No`; `worker approve --dry-run` on it: `escalate: .ravdo/ravdo changelog can accept an edit of a released changelog section`. Canceled; nothing ran.

**Deviations.** The worker's sandbox blocked an interactive pane; the coordinator captured it.

**Discoveries and limits.** A standalone scratch repo under the trusted worktree folder gets a folder-trust dialog; a git worktree of the trusted repo does not, so live captures should use a detached worktree.

**Follow-ups** (task ids). None.

## Implementation notes (worker)

Reachable: `worker launch` copies the settings into every new Claude worktree.

## Integration notes (coordinator)

Closed with `worker close` (no commits to merge). CDR candidates: none.
