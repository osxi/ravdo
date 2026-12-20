---
id: doc-cir-213
title: 'CIR-0213: RV-299: a quoted >& target is held by Claude Code settings but runs under the Codex rules'
type: other
created_date: '2026-12-20'
---

# CIR-0213: RV-299: a quoted >& target is held by Claude Code settings but runs under the Codex rules

Title: RV-299: a quoted `>&` target is held by Claude Code settings but runs under the Codex rules.

Worker: claude sonnet high. Status: done · Tasks: RV-299 · Decisions: none · Commits: see Commit.

**Scope / outcome.** Live probe of `git log >&'$''(echo ran)'`. Claude Code 2.1.353 with the shipped settings holds it (default and `acceptEdits`), because it refuses a `$` in a redirect target. Codex 0.177.3 with the shipped rules in a `workspace-write` sandbox runs it unprompted, also a forbidden command inside the target.

**Changes.** `worker-approvals.md` paragraph; CHANGELOG line.

**Verification.** Probes as in the handoff; worker `check --jobs 4`: `All checks passed. (556s)`. Not verified: interactive pane, other Codex modes, macOS, zsh.

**Discoveries and limits.** The Codex gap is invisible to `worker approve` (RV-292's limit: only prompted lines are seen). Findings do not reshape RV-288 or RV-306.

**Follow-ups.** PRC-137, PRC-138 (ids to be assigned by the coordinator).

## Implementation notes (worker)

## Integration notes (coordinator)
