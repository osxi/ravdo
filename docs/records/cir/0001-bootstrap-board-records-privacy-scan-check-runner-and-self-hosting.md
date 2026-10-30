---
id: doc-cir-1
title: 'CIR-0001: Bootstrap: board, records, privacy scan, check runner and self-hosting'
type: other
created_date: '2026-10-29'
---

# CIR-0001: Bootstrap: board, records, privacy scan, check runner and self-hosting

Status: done 2026-10-29 · Tasks: RV-1 · Decisions: ADR-0001, ADR-0002, ADR-0003, ADR-0004 · Commits: see git log

**Scope / outcome.** The hand-built core that lets ravdo run its own board. The repo is a ravdo project in self mode (`.ravdo` -> `framework/`) with a seeded backlog of 25 tasks across 8 milestones.

**Changes.**
- `framework/lib/ravdo/`: `config` (ravdo.toml via tomllib, defaults, root discovery), `board` (ready list, board problems, debt/gate), `backlog_create` (serialized creation, unique roadmap ids), `records` (ADR/CDR/CIR, Backlog.md links, index), `privacy_scan`, `check` (quick steps, then project jobs in parallel with logs in `reports/check/`), `blocks` (managed blocks), `init` (`init --self` only), `cli`.
- Ported from the source project's tools and generalized: prefix, debt label and threshold, privacy allowances and the root path are passed in instead of read from globals.
- Managed block templates for AGENTS.md, CLAUDE.md and .gitignore; scaffold files (charter, vision, lessons, backlog config, standing milestones).
- Kickoff for ravdo itself: vision, charter, ADR-0001..0004, milestones m-0..m-7, tasks RV-2..RV-26.

**Verification.** `.ravdo/ravdo doctor`, `ready`, `records check` and `check` run against this repo; `check` printed `All checks passed.` with 49 unit tests. Not verified: `backlog` commands were exercised only for task create/edit/milestone list (all worked); Windows and macOS not tried; Python versions other than 3.14 not tried.

**Deviations.** Ported tests came across with the code, not strictly RED first; the new tests (blocks, config, check, init) were written after the code. `lint` is `compileall` until RV-23 (ruff is not installed here). The LICENSE copyright holder is "osxi".

**Discoveries and limits.** The privacy scan caught deliberate fake emails in ravdo's own tests, so fixtures carry `# privacy-ok`. `init` outside self mode prints that it is not built yet (RV-2).

**Follow-ups.** RV-2..RV-26 (the seeded backlog).

## Implementation notes (worker)

Done by the coordinator directly; no workers.

## Integration notes (coordinator)

Single author, one commit. `check` green before commit.
