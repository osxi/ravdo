---
id: decision-cdr-13
title: 'CDR-0013: Upgrade waits for the target release and restores only the ignored price override'
date: '2026-11-29'
status: accepted
---

# CDR-0013: Upgrade waits for the target release and restores only the ignored price override

Status: accepted

**Context.** RV-262: an upgrade ended by Ctrl-C, SIGTERM or SIGHUP must leave the tree as before or say how to restore it. The batch 8 approval chose to print the restore command, not restore files. Two things got in the way. The installed side ran the target release with `subprocess.call`, which kills it on Ctrl-C and orphans it on SIGTERM, so its message could be lost. And git ignores the local price override, so no git command can recover it once `.ravdo/` is replaced.
**Decision.** The installed side waits for the target release to exit. Meanwhile it ignores Ctrl-C (the terminal sends it to the target too) and passes SIGTERM and SIGHUP on. Without a new commit, the target puts back only the local price override (or removes one the upgrade created) and prints the command that restores the rest. It never restores a tracked file. With a new commit, it keeps the commit and names the index repair.
**Consequences.** The override is an exception to "print, do not restore". The waiting ships in the installed version: it takes effect only on upgrades run by an install that holds it, and later releases inherit it. A target that hangs needs a signal it honors or SIGKILL; SIGINT sent only to the installed side does nothing. Exit status is 128 plus the signal number (a closed terminal gave 120, and cannot show the message; RV-274). Alternatives not taken: keep `subprocess.call`; `exec` the target (loses the temp-directory cleanup); restore every file; leave the override lost. Not tested on macOS or Windows.
**Links.** RV-262, CIR-0179, RV-274, RV-275. Evidence: `InterruptedUpgradeTest`; hand runs on a pseudo-terminal with old and new installed sides.
**Acceptance.** Accepted as built by the human 2026-11-29 (interactive decision during batch 8); clears RV-262's review-debt. Follow-ups: RV-274, RV-275.
