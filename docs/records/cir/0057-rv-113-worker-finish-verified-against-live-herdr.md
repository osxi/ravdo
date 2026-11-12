---
id: doc-cir-57
title: 'CIR-0057: RV-113 worker finish verified against live Herdr'
type: other
created_date: '2026-11-11'
---

# CIR-0057: RV-113 worker finish verified against live Herdr

Status: done 2026-11-11 · Tasks: RV-113 · Decisions: none · Commits: merge 1413ccf (RV-125 close-out)

**Scope / outcome.** The Herdr shapes RV-33 assumed from a fake (agent exit, workspace matched by worktree path, workspace close --group) hold on live Herdr.

**Changes** (significant only). None; verification only.

**Verification** `worker finish RV-125` on a real Claude worker in Wave 3 printed ok for exit agent rv125, telemetry harvest, remove worktree and close workspace. Afterwards `herdr workspace list` no longer listed rv-125 and `git worktree list` no longer had its worktree.

**Deviations.** The scratch task was a real wave slice (RV-125) instead of a throwaway task.

**Discoveries and limits.** Only a Claude worker was verified; a Codex worker's exit gets verified when RV-75 closes in this wave.

**Follow-ups** (task ids). None.
