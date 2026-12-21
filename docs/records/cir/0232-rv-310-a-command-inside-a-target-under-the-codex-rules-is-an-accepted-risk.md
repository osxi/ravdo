---
id: doc-cir-232
title: 'CIR-0232: RV-310: a command inside a >& target under the Codex rules is an accepted risk'
type: other
created_date: '2026-12-21'
---

# CIR-0232: RV-310: a command inside a >& target under the Codex rules is an accepted risk

Title: RV-310: a command inside a `>&` target is an accepted risk under the Codex rules.

Worker: claude sonnet high. Status: done · Tasks: RV-310 · Decisions: none (human answer in the task notes) · Commits: 923fd2e.

**Scope / outcome.** No Codex rule can see inside a redirect target, so the gap from RV-299 is recorded as an accepted risk, with the `workspace-write` sandbox as the remaining guard. Rules unchanged.

**Changes.** `worker-approvals.md`, a rules comment, one test, CHANGELOG.

**Verification.** `check --jobs 4`: `All checks passed. (316s)`; full `test_worker` OK; live probes as in the handoff (0.177.3).

**Discoveries and limits.** A script with a redirect, `$` or heredoc matches no shipped rule, including `forbidden` ones. A `bash -lc` prompt rule would also stop routine lines. The sandbox allows worktree and `/tmp` writes, so it does not bound `.ravdo/ravdo changelog accept 1.0.0 2>&1`, which writes its record in the worktree: by inference (not run) it skips the RV-264 prompt. Not verified: interactive pane, other versions, macOS.

**Follow-ups.** PRC-152 (id to be assigned by the coordinator).

## Implementation notes (worker)

## Integration notes (coordinator)

Merged by `worker finish` (f707e07): `check --full` `All checks passed. (448s)`, hosted CI passed. Worker claude sonnet high, first pass. Outcome is the human's batch 12 answer: no Codex rule can see inside a redirect target, so it is an accepted risk; the workspace-write sandbox refuses the network, a sibling of the worktree and the git directory. Discovery: the same gap covers every script Codex does not split, so `forbidden` and `prompt` rules (git push, gh, changelog) do not apply to `git push 2>&1`; the sandbox still blocks the push, and `worker finish` stops on a changed `.ravdo-changelog.json` until the coordinator reviews it. Follow-up RV-330 (PRC-152, P2 spike). Not verified: an interactive Codex pane, other Codex versions or modes.
