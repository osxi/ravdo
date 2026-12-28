---
id: RV-424
title: '[CORE-125] Claude workers run in the OS sandbox on macOS'
status: Done
assignee:
  - '@claude'
created_date: '2026-12-28T00:00:46Z'
updated_date: '2026-12-28T01:54:57Z'
field_updated_at:
  status: '2026-12-28T01:54:57.716Z'
  assignee: '2026-12-28T01:33:05.731Z'
  content: '2026-12-28T01:54:57.716Z'
labels:
  - P2
  - size-M
  - lane-core
milestone: m-11
dependencies:
  - RV-390
decisions:
  - decision-cdr-60
priority: medium
type: feature
ordinal: 421000
workflow_history:
  - at: '2026-12-28T00:00:46Z'
    status: To Do
  - at: '2026-12-28T01:33:05Z'
    from: To Do
    status: In Progress
  - at: '2026-12-28T01:54:57Z'
    from: In Progress
    status: Done
    checked: {ac: [1, 2, 3, 4, 5], dod: [1, 2, 3, 4, 5]}
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
On macOS, `worker launch` starts Claude workers in the OS sandbox, with its limits documented.

## Why (user value)
Why: security. Launch refuses there today, so people run workers with their own permissions. A probe showed that the sandbox works on macOS after small changes.

## Scope
As CDR-0060 decides, on macOS only:
- `allowRead` also names the worktree and the shared `.git`; without them a worker cannot read its own files.
- Deny reading `~/Library/Keychains`: without it a worker read a fake Keychain item with `security`.
- Deny the folders that exist in Claude Code's shared temp folder at launch. Denying the whole folder breaks its commands.
- A preflight and a `doctor` line that need no `bwrap` or `socat`.
- The worker contract and docs: a refused write fails with an error, `ps` and listening on a port are refused, and `mktemp` needs a template. Update the platform statements in `worker-sandbox.md`, `SECURITY.md`, `README.md` and the guide.

## Out of scope
Making ravdo's own suites pass inside the macOS sandbox. Isolating temp files of sessions that start later: a documented limit.

## Verification
Failing tests first, for the settings on each platform. Then on a real Mac with synthetic files: launch, edit, commit, `finish` and `resume`, headless and in a Herdr pane; and each hold in the research note again, with its control.

## Decisions
CDR-0060, ADR-0008. Evidence: `docs/research/2026-12-27-worker-sandbox-on-macos.md`.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 On macOS worker launch starts a sandboxed Claude worker that edits, commits and is finished, headless and in a Herdr pane
- [x] #2 On a real Mac a fake Keychain item and another session's existing temp folder are refused, with controls that succeed
- [x] #3 The settings written on Linux do not change
- [x] #4 When the sandbox cannot run on macOS, launch refuses before it creates anything and says why
- [x] #5 The docs state what is held on macOS and the limits of CDR-0060
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 check --full is green
- [x] #2 Privacy scan is clean
- [x] #3 Worker handoff read; Final Summary written (CIR linked if one was needed)
- [x] #4 Docs updated if behavior changed
- [x] #5 Follow-ups filed as tasks only for user impact or the security boundary; other edge cases are Known limitations lines
<!-- DOD:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
RED: 13 of 36 sandbox tests failed first. Live tests on macOS 27.3 with Claude Code 2.1.358, synthetic data only, with the human's approval; everything made for them was removed. No worker built this, so there was no handoff to read. The settings and contract for Linux were compared with the old code by naming the platform on a Mac: identical. A real Linux run is CI's.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
On macOS worker launch now starts Claude workers in the OS sandbox (Seatbelt), as CDR-0060 decides; a user reaches it with a plain worker launch, with nothing to install. Launch opens the worktree, the shared .git and sandbox_write for reading, hides ~/Library/Keychains and the temp folders of other sessions that exist at launch, and refuses before it creates anything when sandbox-exec does not hold. Shown live: launch, edit, commit and finish, headless and in a Herdr pane, plus send, refresh and resume; each hold of the research note with its control, in headless turns. In the pane only the refusal of ps was shown: the worker there declined the hold probes. Not tried: a real Keychain item, a separate workflow folder, an Intel Mac. Limits are in worker-sandbox.md, On macOS. check --full passed. No CIR needed.
<!-- SECTION:FINAL_SUMMARY:END -->
