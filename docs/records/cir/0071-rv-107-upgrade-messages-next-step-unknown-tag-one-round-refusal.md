---
id: doc-cir-71
title: 'CIR-0071: RV-107 Upgrade messages: next step, unknown tag, one-round refusal'
type: other
created_date: '2026-11-24'
---

# CIR-0071: RV-107 Upgrade messages: next step, unknown tag, one-round refusal

Status: done 2026-11-24 · Tasks: RV-107 · Decisions: none · Commits: 033c2fb

**Scope / outcome.** `upgrade --check` now ends with `next: <command>`, the exact shell-quoted command to run, keeping the source, tag and action flags, and it explains `source: local`. An unknown `--to` tag says it was not found at the source and lists the available tags instead of showing the raw git clone error and temp path. The dirty-tree refusal also names managed files that differ from the lock, so one round fixes both. `--check` and the real upgrade share one wording for the managed-file refusal. Upgrade behavior is unchanged.

**Changes** (significant only). framework/lib/ravdo/upgrade.py, tests/test_upgrade.py.

**Verification** The tests drive the installed CLI as a subprocess and run the printed commands for a local checkout with spaces in its path and for a tagged URL. Worker `check --jobs 4`: All checks passed (410s). Coordinator `worker finish` `check --full`: All checks passed (423s). Not verified: remote network failures and live hosted repositories; synthetic local git URLs stand in for them.

**Deviations.** The running release hands the next command to the target release in the private environment variable `RAVDO_UPGRADE_NEXT_COMMAND`, not a new CLI flag that older target releases would reject. Available tags are fetched only after a clone fails.

**Discoveries and limits.** The Codex worker's command shells kept an old PATH without the asdf shims; an explicit login shell fixed it (the coordinator added the shims to ~/.profile).

**Follow-ups** (task ids). None.

## Implementation notes (worker)

Worker: codex gpt-6.1-sol effort medium (wave 2026-11-24).

## Integration notes (coordinator)

CDR candidates: none. Reachable: yes, every `upgrade --check` and every refused upgrade.
