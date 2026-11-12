---
id: doc-cir-61
title: 'CIR-0061: RV-128 and RV-106 upgrade --sync-agents and the forced-upgrade list'
type: other
created_date: '2026-11-11'
---

# CIR-0061: RV-128 and RV-106 upgrade --sync-agents and the forced-upgrade list

Status: done 2026-11-11 · Tasks: RV-128, RV-106 · Decisions: none · Commits: 7ca8c97, a93c8e1, merge 0afb373

**Scope / outcome.** After editing `[project] agents`, `upgrade --sync-agents` brings the agent files in line at the installed version. A forced upgrade now names each locally edited managed file it replaced, and says the old contents are in the commit before the upgrade commit.

**Changes** (significant only). `upgrade --sync-agents [--from]` is same-version only and refused when a newer release is the target. It re-copies `.ravdo/` for the current agents, refreshes the blocks and commits `Sync ravdo agent files (vX)`. Every upgrade and sync now drops the ravdo block from CLAUDE.md in a project without claude, deleting the file when nothing else is left in it. New `blocks.remove`. Usage text and a README section.

**Verification** Worker: RED captured (4 new sync tests plus the force assertions); `test --full` 51 modules OK; `check --jobs 4` green. Coordinator: `worker finish RV-128` merged cleanly next to RV-76's price-preservation code in `upgrade.apply` (the order was checked: the override is restored after the re-copy, so a sync keeps applied prices); `check --full` passed. Not verified: a sync from a real tag install or a git-url source.

**Deviations.** Kept as an `upgrade` flag rather than a new command, because the files for unselected agents come only from a release tree. A local-source install needs `--from`. Removing the CLAUDE.md block on upgrade changes CIR-0052's "left as it is" (init still leaves it). Provider/model/effort: claude/sonnet/medium.

**Discoveries and limits.** `--sync-agents --force` does not print the replaced-files list, because the sync path returns before it. The v0.2.0 CHANGELOG should mention `--sync-agents` and the forced-upgrade list (RV-129).

**Follow-ups** (task ids). None; the CHANGELOG lines go with RV-129.
