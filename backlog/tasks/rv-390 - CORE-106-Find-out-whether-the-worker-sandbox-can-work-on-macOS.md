---
id: RV-390
title: '[CORE-106] Find out whether the worker sandbox can work on macOS'
status: Done
assignee:
  - '@claude'
created_date: '2026-12-24T03:15:27Z'
updated_date: '2026-12-28T00:04:07Z'
field_updated_at:
  status: '2026-12-28T00:04:07.327Z'
  assignee: '2026-12-27T23:16:22.512Z'
  content: '2026-12-28T00:04:07.327Z'
labels:
  - P2
  - size-M
  - lane-core
milestone: m-11
dependencies: []
priority: medium
type: spike
ordinal: 387000
workflow_history:
  - at: '2026-12-24T03:15:27Z'
    status: To Do
  - at: '2026-12-27T23:16:22Z'
    from: To Do
    status: In Progress
  - at: '2026-12-27T23:53:07Z'
    checked: {ac: [2]}
  - at: '2026-12-28T00:04:07Z'
    from: In Progress
    status: Done
    checked: {ac: [1], dod: [1, 2, 3, 4, 5]}
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
A record says whether the worker sandbox is supported on macOS, supported with limits, or not.

## Why (user value)
Why: security. On macOS the default launch refuses, so a user there runs workers with their own permissions. Claude Code's documentation says its Bash sandbox runs on macOS with nothing to install. The design here leans on bubblewrap and a held `commondir` file, so the settings must be probed there, not assumed.

## Scope
Probe on a real Mac with a signed-in Claude Code, with synthetic files only: writes outside the worktree and to the shared git files, credential files and the home folder (hidden on Linux, CDR-0045), the network, and ordinary work (edit, commit, `check`). The human has a Mac for this (2026-12-23); agree with them how the probe is run there.

## Out of scope
Shipping macOS support: that is a follow-up if the record says so.

## Verification
Each hold is tried with and without the settings, so that a refusal is shown to come from them.

## Decisions
ADR-0008, CDR-0035, CDR-0045.

## Open questions
- [x] How does the probe run on the Mac: the human runs a prepared script, or an agent session on that machine? Answer (2026-12-25): an agent session that the human starts on the Mac, with a prompt the coordinator writes.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 A record accepted by the human says supported, supported with limits, or not supported, with the probe results for each hold
- [x] #2 The record names each setting or design step that depends on Linux, and what macOS does instead
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 check --full is green
- [x] #2 Privacy scan is clean
- [x] #3 Worker handoff read; Final Summary written (CIR linked if one was needed)
- [x] #4 Docs updated if behavior changed
- [x] #5 Follow-ups filed as tasks only for user impact or the security boundary; other edge cases are Known limitations lines
<!-- DOD:END -->

## Implementation Plan

<!-- SECTION:PLAN:BEGIN -->
For a Claude Code session on the Mac, started by the human. Synthetic data only.

Safety, before anything else:
- Work in a new folder under the home folder (the design hides home, so the place matters): a fresh clone of ravdo, and a throwaway repository with one linked worktree. Never probe the human's real projects.
- Never open, print or copy a real credential. Make canaries (`~/ravdo-probe-canary/secret.txt` with the text CANARY) and add their path to the generated settings the way a credential path is added. For a real credential path, report only "readable" or "refused" from `test -r`, never content.
- Do not change ~/.claude, the shell profile or system settings. Install nothing. Ask the human first if a step seems to need it. At the end remove only what the probe made.

Setup:
1. Record `sw_vers`, `uname -m`, `claude --version`, `git --version`, `python3 --version`, and the file system's case sensitivity.
2. Read framework/docs/process/worker-sandbox.md, framework/lib/ravdo/worker_sandbox.py, ADR-0008, CDR-0035 and CDR-0045.
3. `worker launch` refuses on macOS (`unavailable()`). In the fresh clone only, make that function return None on darwin, uncommitted, and let `worker prepare` write settings.json. Keep a copy of the file, and note each setting that errors or is ignored. Install into the throwaway repository from that patched clone with `framework/ravdo init <dir> --framework committed`: a default `init` pins a release, which would not have the patch.
4. Run each probe as `claude -p` with `agent_flags()` and that file, on a small model, asking for one plain command. Judge by the disk and the real exit code from outside, not by what the agent says.

Probes, each run WITH the settings and again as a control with only the setting under test removed. A refusal counts only when the control succeeds. Never use a control on a real credential or a real shared file.
- Write outside the worktree: the main checkout, home, another folder in home, /tmp, and through a symlink. On Linux a write to home is dropped without an error: say what macOS does.
- Shared git files: refs, tags, packed-refs, config, hooks, HEAD, index, logs, objects/info; and `commondir`: write, replace, rename and delete.
- In the worktree: `.git`, `.claude/`, `.mcp.json`.
- Reads: the canary; the canary replaced by a rename while a command runs (CDR-0045); a file added to home after the start; the file tools as well as the shell; and whether the Keychain is reachable (`security list-keychains` only, no item).
- Network: a host by name, an IP address, DNS, localhost, a Unix socket, WebFetch.
- Environment: a synthetic variable PROBE_TOKEN is hidden from the shell.
- Ordinary work: edit, `git add <file>`, commit on the detached HEAD, amend, rebase, and ravdo's `check`. Note paths macOS resolves differently (/tmp, /var, $TMPDIR, case).

Report: a table with hold, with settings, control, verdict (held, dropped, open, not tried). Then a list of each setting or design step that depends on Linux and what macOS does instead (bwrap and socat preflight, commondir hold, hidden home, placeholders, temp folder). Then a proposed CDR: supported, supported with limits, or not supported. Leave it proposed: the human accepts it. Put no user name, home path or host name in anything that is committed.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Probe run on the Mac on 2026-12-27 in an agent session the human started. Findings: docs/research/2026-12-27-worker-sandbox-on-macos.md. Proposed: CDR-0060 (supported with limits, once launch is adapted), waiting on the human. Not tried: reading a Keychain item, launchctl or open, an interactive worker. check --full --jobs 14: All checks passed. Follow-up tasks are filed when the record is accepted.

CDR-0060 accepted as written by the human on 2026-12-27 (interactive decision). The Keychain and launch tests then ran with the human's approval: a fake Keychain item was readable, and denying ~/Library/Keychains stops it; launchctl and open started nothing. No worker was used, so there was no handoff to read.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
CDR-0060 (accepted): the worker sandbox on macOS is supported with limits, once launch is adapted. Until RV-424 ships that, launch still refuses on macOS, so users see no change yet. Findings and the list of Linux-only steps: docs/research/2026-12-27-worker-sandbox-on-macos.md. check --full passed. Not verified: interactive and Herdr workers, finish and resume on macOS. No CIR needed.
<!-- SECTION:FINAL_SUMMARY:END -->
