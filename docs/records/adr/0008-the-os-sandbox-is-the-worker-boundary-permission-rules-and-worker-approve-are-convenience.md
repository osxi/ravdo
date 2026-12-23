---
id: decision-adr-8
title: 'ADR-0008: The OS sandbox is the worker boundary; permission rules and worker approve are convenience'
date: '2026-12-21'
status: accepted
---

# ADR-0008: The OS sandbox is the worker boundary; permission rules and worker approve are convenience

Status: accepted

**Context.** Twelve batches turned review edge cases into about 70 `worker approve` and ask-rule
tasks. Both layers judge command text, and each shell, git option and provider adds forms they
cannot read: Claude Code sometimes matches a rule against a whole line (CDR-0027), and no Codex
rule sees inside a redirect target (accepted risk, RV-310, in `worker-approvals.md`). On
2026-12-21 the human decided, in the go-public plan, that the OS sandbox is the worker boundary.

**Decision.**

1. A worker's boundary is the OS sandbox: the operating system limits what the worker can write,
   read and reach on the network, whatever its command text says. Where a provider's file tools
   run outside that sandbox, the deny entries that cover them are part of the boundary (RV-343).
2. All other permission rules (the shipped Claude settings and Codex rules) and `worker approve`
   are convenience. They cut prompts and catch ordinary mistakes. A way around them is not a
   security defect.
3. A gap in them is a line under `## Known limitations` in the owning doc. It becomes a task only
   for real user impact. A gap in the sandbox is a gap in the security boundary and becomes a
   task.
4. This record supersedes CDR-0010, CDR-0011, CDR-0012, CDR-0015, CDR-0016, CDR-0021, CDR-0022,
   CDR-0024, CDR-0025, CDR-0027 and CDR-0028. It changes no behavior: what they describe stays
   as built until a later task changes it (RV-344), and such a change no longer needs a record
   that supersedes them.

**Alternatives.**

- Keep hardening the parser and the rules. Each fix models one more shell or git behavior, with
  no point at which the list is known to be complete.
- Judge commands in a `PreToolUse` hook. It still judges command text; RV-345 studies a hook
  only as a way to replace reading worker panes.
- Remove the permission layer now. Nothing would replace it for Claude Code workers until the
  sandbox lands.

**Consequences.**

- The sandbox for Claude Code workers is not built yet (RV-343, after the public release). Until
  it lands, ravdo enforces no OS boundary on them: the permission layer is all there is, it has
  known gaps, and new gaps are still recorded as limitations. Accepting this record accepts that
  risk.
  *Update 2026-12-23 (RV-343):* the sandbox is built for Claude Code workers on Linux and on by
  default. A launch refuses when it cannot run; `[worker] sandbox = "off"` opts a project out, which
  leaves the permission layer as described above. Tested limits and known gaps:
  `framework/docs/process/worker-sandbox.md`.
- Codex workers already run in the `workspace-write` sandbox. It is not total: it allows writes
  in the worktree and `/tmp` and does not limit what a script reads (`worker-approvals.md`).
- RV-343 and its probe target Linux (bubblewrap). This record claims nothing for other
  platforms. If the sandbox cannot run, a new record must revisit this one.
- Docs that describe `worker approve` or the shipped rules as a guard must say they are not the
  boundary.

**Links.** RV-335, RV-343 (sandbox), RV-344 (shrink the permission layer), RV-345, CIR-0232,
and the eleven CDRs named above.

**Acceptance.** Accepted by the human on 2026-12-22 in the coordinator session, as written, after
being told that no OS boundary is enforced on Claude Code workers until RV-343, that deny entries for
file tools outside the sandbox count as boundary, and that deny rules such as `git push` are only
convenience; recorded on RV-335. Follow-ups: RV-343 and RV-344, already on the board.
