---
id: doc-cir-168
title: 'CIR-0168: RV-248: doctor probes the tool behind bare assignments'
type: other
created_date: '2026-11-28'
---

# CIR-0168: RV-248: doctor probes the tool behind bare assignments

Worker: codex gpt-6.1-sol medium.

Status: done 2026-11-28 · Tasks: RV-248 · Decisions: None · Commits: edf8fa4

**Scope / outcome.** Doctor now probes uvx for `UV_CACHE_DIR=.uv-cache uvx`, in both configured
commands and extra checks. Quoted values and multiple bare assignments are supported.

**Changes.** Extend `doctor_checks.command_tool`; add regression and boundary coverage; document
the behavior in the changelog. No configuration change or dependency added.

**Verification.** RED captured eight regression failures. GREEN: three related full-mode modules;
live missing-uvx doctor output confirmed in both tables. Final fast check result recorded above.

**Deviations / limits.** Bare assignment-only commands have no tool. Valid shell variable names
distinguish assignments from executables containing `=`. This remains a simple command probe.

**Follow-ups.** None.

## Implementation notes (worker)

Reachable through normal `.ravdo/ravdo doctor` with a bare assignment prefix in `[commands]`
or `[check.extra]`; no setup or migration is required. Existing installations receive the fix
through normal upgrade.

## Integration notes (coordinator)

Merged with `worker finish`; `check --full` green; pushed. No CDR candidate. The coordinator first named the wrong record (CIR-0160) and corrected it to CIR-0159.
