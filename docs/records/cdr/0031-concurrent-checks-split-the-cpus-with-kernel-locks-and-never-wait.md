---
id: decision-cdr-31
title: 'CDR-0031: Concurrent checks split the CPUs with kernel locks and never wait'
date: '2026-12-22'
status: accepted
---

# CDR-0031: Concurrent checks split the CPUs with kernel locks and never wait

Status: accepted

**Context.** RV-338: three workers testing at once pushed a full check past its 900s timeout on a 4-CPU machine.
**Decision.** While its test stage runs, each check holds an `flock` on a file in `/tmp/ravdo-cpu-<uid>` (`RAVDO_CPU_DIR` moves it or turns it off). Two or more running checks each get the CPUs divided by their number, rounded up, as `export RAVDO_JOBS=N;` in the command string. No check waits for another.
**Consequences.** The kernel releases a share on a kill or a reboot, and any check runner passes it on. It is on for every project, but only test commands that read `RAVDO_JOBS` slow down. The total can exceed the CPUs, since the first check keeps its width. `RAVDO_CPU_DIR` is a public name. Alternatives not taken: a waiting semaphore (one hung check blocks all), PID files (stale after a reboot), a fixed cap in the settings.
**Links.** RV-338, CIR-0249
**Acceptance.** Accepted as built by the human 2026-12-22 (interactive decision after merge).
