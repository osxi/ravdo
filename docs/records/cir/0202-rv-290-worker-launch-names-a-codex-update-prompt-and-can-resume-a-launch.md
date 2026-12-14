---
id: doc-cir-202
title: 'CIR-0202: RV-290: worker launch names a Codex update prompt and can resume a launch'
type: other
created_date: '2026-12-13'
---

# CIR-0202: RV-290: worker launch names a Codex update prompt and can resume a launch

Worker: claude sonnet medium.

Status: done 2026-12-13 · Tasks: RV-290 · Decisions: none · Commits: 2672aac

**Scope / outcome.** `worker launch` names a Codex startup update prompt as an update prompt (not folder trust), sends it no key and leaves the pane open. New `worker resume` sends the rendered contract to the agent running in a retained worktree, records a Codex start and claims the task, replacing the hand-run steps of CIR-0195.

**Changes** (significant only). `launcher_herdr.py` reads the visible screen; new `worker_resume.py`; shared after-launch steps in `worker.py`; tests; `delegation.md`, `worker-launchers.md`, `worker/README.md`, README, CHANGELOG.

**Verification** RED: 15 failures in `test_worker`. GREEN: worker, launcher and nearby suites under `test --full`; worker `check --jobs 4`: `All checks passed.`; coordinator `check --full` green at merge. Not verified: a real update prompt (installed Codex 0.177.3 is current; dialog strings taken from the binary), a real Herdr resume.

**Deviations.** The update-prompt pane stays open for the human. Resume is Herdr-only, refuses a task already In Progress or Done, and does not apply the hourly Codex cap.

**Discoveries and limits.** Before, a launch that Herdr reported ready during the update dialog could have typed the contract into it (not observed). Detection depends on Codex's wording.

**Follow-ups** (task ids). RV-297, RV-298.

## Implementation notes (worker)

Reachable: a launch that stops at an update or folder-trust prompt prints the `worker resume` line; `ravdo worker` usage lists it.

## Integration notes (coordinator)

Merged with `worker finish`; `check --full` green; pushed. Follow-up ids renumbered (PRC-129 was taken by RV-292).
