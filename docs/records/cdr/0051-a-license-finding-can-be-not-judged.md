---
id: decision-cdr-51
title: 'CDR-0051: A license finding can be not judged'
date: '2026-12-24'
status: accepted
---

# CDR-0051: A license finding can be not judged

Status: accepted

**Context.** pnpm, yarn and bun lock optional packages for every system but install only the host's, so one esbuild dependency gave 22 unknown licenses and failed the check (RV-369).
**Decision.** A `[commands].licenses` command may give a dependency a null license and `not_judged: "optional dependency for another system"`. `check` prints it every time and does not fail on it. The Node preset says so only when the lockfile's system, processor or C library excludes the host. Anything else that is unknown still fails.
**Alternatives.** `ravdo-skip:` (CDR-0048): it is for a whole command, and the other dependencies are still judged. Pass every absent optional package: hides one that is missing for another reason.
**Consequences.** Yarn 1 lockfiles name no system, so those projects still fail. Any other value of the field fails the check.
**Evidence.** `test_licensing.py`, `test_node_licenses.py`, `test_node_optional_platforms.py`; the coordinator ran real Vite projects with pnpm, bun, yarn 1 and yarn 4.
**Links.** RV-375, RV-369, CDR-0048
**Acceptance.** The behavior was decided by the human on 2026-12-23 (task notes); the field carries it out.
**Update 2026-12-24.** The human extended the decision (RV-393, not built yet): a missing package that only an excluded package needs, and nothing installed needs, is not judged either.
