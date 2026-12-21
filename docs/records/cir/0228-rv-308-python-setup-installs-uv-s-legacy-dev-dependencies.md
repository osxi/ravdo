---
id: doc-cir-228
title: 'CIR-0228: RV-308: Python setup installs uv''s legacy dev-dependencies'
type: other
created_date: '2026-12-21'
---

# CIR-0228: RV-308: Python setup installs uv's legacy dev-dependencies

Title: RV-308: Python setup installs uv's legacy dev-dependencies

Status: worker implementation complete; coordinator integration pending.
Task: RV-308. Related records: CIR-0211, CIR-0225, CDR-0023, CDR-0026.

Scope / outcome: Python preset setup for a pyproject-only project installs legacy
`[tool.uv] dev-dependencies` with runtime dependencies, using pip or the existing uv fallback
for a virtual environment without pip. Coexisting dev extras/groups are combined without
duplicate requirements. Lockfile and requirements-file precedence remain unchanged.

Changes: setup shell detection, helper expansion, regression tests, preset docs and changelog.

Verification: RED captured seven failures before implementation. Both nearby full suites passed
(`2 modules (full, 2 jobs) in 126.4s: OK`). Fast check: `All checks passed. (332s)`;
privacy scan clean.
Real installer tests use synthetic wheels and disabled indexes/offline mode.

Deviations: combine all supported dev declarations through the existing expansion function.
Follow-ups: none. Limits: no remote package index, downstream upgrade or non-Linux verification.

## Implementation notes (worker)

## Integration notes (coordinator)

Merged by `worker finish` (6cf2920): `check --full` `All checks passed. (354s)`, hosted CI passed. Worker codex gpt-6.1-sol medium, first pass; the Codex update prompt was skipped with Esc and the launch resumed. Keeps RV-307's uv fallback (CDR-0026). Not verified: a remote package index, non-Linux.
