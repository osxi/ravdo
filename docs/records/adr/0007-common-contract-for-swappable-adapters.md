---
id: decision-adr-7
title: 'ADR-0007: Common contract for swappable adapters'
date: '2026-10-30'
status: accepted
---

# ADR-0007: Common contract for swappable adapters

Status: accepted

**Context.** ADR-0005 makes public commands replaceable executables. ADR-0006 adds a
real board adapter: normalized data, named/path resolution and an executable conformance
suite. That does not make the other internals pluggable. Records and telemetry instantiate
fixed stores; worker launch and monitoring call Herdr directly. Presets and publication
have no runtime implementation. Replacing a public command also does not replace calls
made inside other bundled commands. The [seam inventory](../../../framework/docs/process/adapters.md)
records the observed implementation and one follow-up for each gap.

**Decision.** Use one executable transport and a
small profile per seam. This extends the design of ADR-0005 and ADR-0006 without changing
their existing wire formats or claiming that unimplemented profiles work today.

### Shared transport

- One process per call: `<executable> <verb> [args]`, UTF-8 JSON object on stdin
  (`{}` when empty), exactly one JSON object on stdout, diagnostics on stderr. No shell
  interpolation for adapter arguments. Run in the project root. Public command plugins
  retain ADR-0005's caller working directory and passthrough output instead.
- Pass `RAVDO_ROOT`, `RAVDO_PROTOCOL=1` and `RAVDO_CONFIG` using ADR-0005's temporary
  resolved-config file; remove it after the call. No adapter reparses TOML.
- Resolve a configured name to `ravdo-<seam>-<name>` in the project plugin directory,
  bundled plugins, then PATH; an explicit path resolves relative to the project root.
  Keep `board` and `ravdo-board-<name>` unchanged. Future selector keys and seam names
  are specified by the implementation tasks, not silently recognized by this ADR.
  A bundled in-process optimization must have identical results and pass the same suite
  through its executable entry point. Missing selected adapters are errors, never a
  reason to silently switch backends. An unavailable seam is reported as unavailable.

### Capabilities and versions

Every structured adapter supports `capabilities`, with
`{"protocol":1,"name":"synthetic","verbs":["capabilities", "..."]}`. The seam's
profile defines required verbs, inputs, outputs and invariants; optional verbs are
negotiated through `verbs` before use. Additional capability fields are optional and
must be documented by the profile (board retains `passthrough`). Unknown result fields
are ignored; required fields and types are validated. A missing required verb, invalid
capabilities object or unsupported protocol prevents use with an actionable error.

Protocol 1 is the existing envelope, not a new incompatible board protocol. Adding an
optional capability can stay on v1; changing a required shape, semantic invariant or verb
requires a protocol bump, migration and CHANGELOG entry under ADR-0002. Existing board
v1 adapters keep their exact verbs, task keys, status mapping and JSON results. The
shared harness must retain the current board conformance suite, not replace it with
only transport checks.

### Errors and lifecycle

Exit 0 means success with the profile's result object. Exit 1 means adapter failure
with `{"error":"actionable explanation"}`; an optional `code` string may classify it
(`invalid-input`, `not-found`, `conflict`, `unsupported-verb`, `unavailable`). Consumers
must still accept v1 board errors without a code. Unknown verbs fail without mutation.
Launch failures, signal death, timeout, non-object/malformed JSON and missing required
fields become host errors naming seam and verb. Do not put diagnostics on stdout or
include credentials in errors. ADR-0005 public commands retain passthrough exit codes,
including 126/127 for execution failures and 128+N for signals.

Host calls must have a bounded timeout with child-process cleanup; timeout policy is
configured by the profile's implementation. Reads and capabilities do not mutate project
state. Profiles define atomicity and retry behavior for writes: no automatic retry of
non-idempotent writes. Board create keeps its atomic roadmap-id constraint. Telemetry
timing stays best effort even when its selected store fails. Notifier failure cannot
turn an incomplete worker into READY. Publishing requires explicit human authorization;
selecting an adapter grants no publication permission.

### Conformance and profiles

Each seam must have a reusable suite runnable against the bundled default and an explicit
BYO executable in a fresh scratch project with synthetic fixtures. Shared checks cover
environment/config cleanup, discovery precedence, capability negotiation, protocol
mismatch, malformed output, errors, unknown verbs and timeout cleanup. Profile checks
exercise semantics through the same host path used in normal operation, including callers
inside bundled commands. No external notifications, publication or credentials in tests.
`check` must gate bundled implementations and the inventory must link the suite and gap
task until it exists. Existing unit tests alone are not BYO conformance.

The inventory defines the proposed profile verbs for each seam. Shell test/format commands
are an explicit legacy command profile: no JSON wrapper is imposed on a user's tools;
the host supplies the adapter semantics. Their suite must cover arguments, root working
directory, exit status, full-test fallback and `RAVDO_JOBS`. The check runner must define
whether it calls those commands through dispatch; today it calls shell settings directly.
No such behavior is changed in this audit.

**Alternatives.** Python-only interfaces prevent language-independent replacement. Whole
command overrides alone leave internal callers coupled and do not prove substitutability.
A universal domain schema would force unrelated stores, commands and launchers into one
shape; shared transport plus small profiles preserves their useful semantics. A long-lived
RPC service adds lifecycle work that this CLI does not need.

**Consequences.** This is a target contract, not an implementation of the gaps. RV-49 adds
only the audit and doctor visibility. RV-59 through RV-68 implement the missing profiles
and conformance after acceptance. Doctor reports actual fixed stores, selected command
overrides, shell configuration and unavailable features without invoking any adapter action.
The additional subprocess cost is acceptable; the Python core stays standard-library only.
**Acceptance.** Accepted by the human on 2026-10-30 in the coordinator session, with no changes; recorded on RV-49. Follow-ups RV-59 through RV-68 are now unblocked.

**Links.** ADR-0002, ADR-0005, ADR-0006, RV-49, RV-59 through RV-68.
