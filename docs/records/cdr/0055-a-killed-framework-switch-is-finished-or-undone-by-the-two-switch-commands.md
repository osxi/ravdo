---
id: decision-cdr-55
title: 'CDR-0055: A killed framework switch is finished or undone by the two switch commands'
date: '2026-12-24'
status: accepted
---

# CDR-0055: A killed framework switch is finished or undone by the two switch commands

Status: accepted

**Context.** `framework pin` and `framework commit` change many files and make one commit. A SIGKILL can stop them anywhere.
**Decision.** `pin.json` appears last in `pin` and goes early in `commit`, so `.ravdo/ravdo` runs in every half state. A marker in the git directory names the switch. The same command finishes it, the other one undoes it; `check`, `doctor`, `upgrade` and `workflow` name both.
**Rationale.** There is no third command to learn, and nothing is lost: edited framework files are refused or left alone.
**Alternatives.** `--continue` and `--abort`; git instructions, as `upgrade` prints.
**Consequences.** After the switch's own commit, undoing it is a new commit. A `pin` stopped before its commit needs the source again.
**Evidence.** `InterruptedTest` kills both commands at every step.
**Links.** RV-399, ADR-0011
**Acceptance.** The human accepted ADR-0011 on 2026-12-24 and left its mechanics to the task.
