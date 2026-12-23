---
id: decision-cdr-35
title: 'CDR-0035: The worker sandbox ships with known gaps in the shared git folder'
date: '2026-12-23'
status: accepted
---

# CDR-0035: The worker sandbox ships with known gaps in the shared git folder

Status: accepted

**Context.** Claude Code opens the shared `.git` to a worker in a linked worktree, and a deny beats an allow, so it cannot be closed as a whole. A file is held only until the host replaces it.
**Decision.** Ship RV-343 with criterion 4 partly met. Refs, config, hooks and the main index are denied; what stays open is listed in `SECURITY.md` and `worker-sandbox.md`.
**Consequences.** A worker can add stray files or damage git objects. While the host commits, a worker command already running could move a packed ref or read a credential file that was just replaced. No way to run code with it was found. Alternative not taken: a separate clone per worker, a large redesign. RV-364 covers closing or detecting the race.
**Links.** RV-343, RV-364, ADR-0008
**Acceptance.** Accepted by the human 2026-12-23, before the merge (interactive decision).
