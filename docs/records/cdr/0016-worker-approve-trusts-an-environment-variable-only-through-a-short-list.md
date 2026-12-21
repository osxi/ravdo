---
id: decision-cdr-16
title: 'CDR-0016: Worker approve trusts an environment variable only through a short list'
date: '2026-11-29'
status: accepted
---

# CDR-0016: Worker approve trusts an environment variable only through a short list

Status: accepted

**Context.** RV-282: an environment prefix can make an allowed command run a program. The list of unsafe names had `EDITOR` and `PAGER` but not `VISUAL`, and missed `XDG_CONFIG_HOME`, `PYTHONUSERBASE`, `RAVDO_BACKLOG_CLI` and `RAVDO_ROOT`; a probe ran a worktree program through each of these five. No list of such names is complete.
**Decision.** An otherwise allowed line escalates (exit 3), under any allow rule and with or without `env`, unless every variable it sets is `RAVDO_JOBS` (digits or empty) or `UV_CACHE_DIR` (any value, path rules apply). After `env`, a glob in the value escalates. Without `env`, a quoted or escaped assignment, which the shell runs as a command, escalates. The older unsafe list stays as an early escalate. No line becomes newly allowed or denied.
**Consequences.** Harmless prefixes (`LC_ALL=C`, `TZ=UTC`, `RAVDO_FULL=1`) need `--once`, with no setting to trust more names (RV-287). A worker that fills a cache in its worktree can point `UV_CACHE_DIR` at it, and uv can run code from its cache (not probed). Configuration files, hooks and variables already set in the shell are not judged. A name in the older list still makes a denied line escalate (RV-286). (2026-12-06: fixed by RV-286, CIR-0191: a deny rule now wins over the name.) The rule sees only lines that prompt (RV-283). Alternatives not taken: a longer unsafe list; trust any `RAVDO_*`; also trust `LC_ALL`, `TZ` or `TMPDIR`; trust only `UV_CACHE_DIR=.uv-cache`; a config key now; hard-deny.
**Links.** RV-282, CIR-0187, CDR-0011, CDR-0015, RV-283, RV-286, RV-287. Evidence: scratch-repository probe (git 2.47.3); three seeded 4000-line differentials (only allow to escalate), with allowed lines run in bash, dash and zsh with stub programs.
**Update 2026-12-21.** RV-335: superseded by ADR-0008 once the human accepts it; until then this decision stands.
**Acceptance.** Accepted as built by the human 2026-11-29 (interactive decision during batch 8).
