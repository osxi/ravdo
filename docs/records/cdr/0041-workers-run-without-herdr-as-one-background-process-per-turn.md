---
id: decision-cdr-41
title: 'CDR-0041: Workers run without Herdr as one background process per turn'
date: '2026-12-23'
status: accepted
---

# CDR-0041: Workers run without Herdr as one background process per turn

Status: accepted

**Context.** Herdr was required to run a wave.
**Decision.** Without `[worker] launcher`, ravdo uses Herdr when it is installed and the bundled headless launcher otherwise; a worker stays with the launcher that started it. A headless worker is one `claude -p` or `codex exec` process per turn, continued by session id, in a worktree under `.ravdo-worktrees/` beside the project. Its monitor reports only working or gone. Launchers support finish and corrections through optional verbs, and `worker finish` refuses when neither the launcher nor a monitor can say that the agent has ended. With `sandbox = "off"` a headless Claude worker is allowed, with a warning at every turn: it loads the worktree's settings and hooks without a trust question.
**Consequences.** A wave needs only git and the agent. A message reaches a headless worker only after its turn, installing Herdr changes where new workers run, and the parent folder must be writable. Alternatives not taken: always ask for the setting, one live process fed over stdin, worktrees inside the checkout, refusing headless without the sandbox.
**Links.** RV-346, ADR-0007, ADR-0008
**Acceptance.** Accepted by the human 2026-12-23 (interactive decision).
