---
id: decision-adr-6
title: 'ADR-0006: The board backend is a plugin; Backlog.md is the default'
date: '2026-10-29'
status: accepted
---

# ADR-0006: The board backend is a plugin; Backlog.md is the default

Status: accepted

**Context.** ADR-0003 hard-wires Backlog.md: `board.py` parses its task frontmatter, `backlog_create.py` wraps its `task create`, `records.py` symlinks records into `backlog/decisions` and `backlog/docs`, `init` scaffolds `backlog/config.yml` and milestones, and `ravdo backlog` shells out to it through npx. Users who prefer another tracker cannot use ravdo, and nothing can be swapped without editing the core.

**Decision.** The board is a backend behind a small interface, resolved like any other plugin (ADR-0005). `[board] backend = "backlog-md"` is the default and ships in the framework, so users get Backlog.md for free. Any other value resolves to `ravdo-board-<name>` (found through the ADR-0005 lookup: project plugin directory, bundled `.ravdo/plugins/`, `PATH`) or to an explicit executable path. The backend speaks JSON, one subprocess per call, over a fixed verb set: `capabilities`, `list`, `get`, `create`, `update-status`, `validate`, `milestones` and `records-sync`. `create` is atomic: it takes the lock, rejects a roadmap id already used by any task (drafts and archived included) and writes the task, so core never checks and then creates; the conformance suite tests concurrent creates. Statuses are a fixed set (`To Do`, `In Progress`, `Done`); a backend maps its own states onto them. Tasks use a normalized shape: id, title, status, lane, labels, milestone, dependencies, priority, size, acceptance criteria, body. The ready list, gates, duplicate-id and milestone checks, and `check` compute on the normalized shape only, in core. Everything Backlog.md specific (file parsing, the create lock, npx, the record symlinks, the config scaffold) moves into the bundled `backlog-md` backend. A conformance suite runs against any backend and gates the default one. This supersedes the Backlog.md-through-npx part of ADR-0003; its Python standard-library rule stays.

**Alternatives.** Keep Backlog.md hard-wired and add adapters later (the coupling only grows); a file-format contract instead of verbs (leaks one tool's layout into every backend); a long-lived RPC backend (not needed at CLI scale).

**Consequences.** `board.py`, `backlog_create.py`, the link half of `records.py` and the Backlog parts of `init`, `doctor` and `cli.py` are refactored behind the interface before more commands depend on them. Init asks which backend to use and defaults to Backlog.md. Other trackers need a plugin and a pass of the conformance suite. Records stay as files in `docs/records`; only their tracker view is backend work. One extra process per board call.

**Links.** ADR-0003 (partly superseded by this record), ADR-0005, RV-28, RV-29
