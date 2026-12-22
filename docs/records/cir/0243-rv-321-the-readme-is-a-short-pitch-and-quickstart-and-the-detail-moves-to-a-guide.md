---
id: doc-cir-243
title: 'CIR-0243: RV-321: the README is a short pitch and quickstart, and the detail moves to a guide'
type: other
created_date: '2026-12-22'
---

# CIR-0243: RV-321: the README is a short pitch and quickstart, and the detail moves to a guide

**Scope / outcome.** The README is now a short pitch, quickstart and first wave for developers who
already use coding agents. The detail moved to `docs/guide.md`.

**Changes.** README.md, docs/guide.md, docs/assets/demo.svg, CONTRIBUTING.md, tests/test_readme.py,
tests/test_install_script.py.

**Verification.** Tests failed first, then passed; the fast check result is in the handoff. Not
verified: rendering on GitHub, badges, tone and hook.

**Deviations.** A static SVG drawn from real output replaces the GIF, because vhs needs tools that
are not installed. The sample approval table was filled in by hand from `telemetry suggest` output.

**Discoveries and limits.** The privacy scan skips `.svg` files, so a test checks this one. With an
asdf `npx` shim and no Node.js version set, `init` skips the kickoff task and `doctor` still passes.

**Follow-ups.** None.

## Implementation notes (worker)

## Integration notes (coordinator)

Merged by `worker finish` (80ee6fb): `check --full` passed, pushed, hosted CI passed. Worker claude opus
medium, first pass. The coordinator read the README, the guide and the tests, and searched the demo
image for paths, names and emails: none. Labeled review-debt: the human judges the hook, the tone and
the rendering on GitHub (diagram, badges, image). No GIF: vhs also needs ttyd and ffmpeg, which the
batch approval did not cover. The "Herdr required for now" wording lands with RV-341. No CDR
candidates, no follow-ups.
