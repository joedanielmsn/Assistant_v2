# Capability ecosystem — source mapping and Phase A implementation plan

**Status:** Implementation-ready proposal; no runtime changes made.  
**Base inspected:** `main` at `078cd91777200374f7cdfc198e1df3938fe9e21b`.  
**Related contract:** `EXTENSIBLE_CAPABILITY_ECOSYSTEM.md`.

## 1. Existing code to preserve

| Concern | Existing source | Keep / change |
|---|---|---|
| Canonical action request and fingerprint | `src/hlna/security/contracts.py` | Keep; registry must not bypass it |
| Exact-match, default-deny policy | `src/hlna/security/policy.py` | Keep; no wildcard or manifest-defined rules |
| Approval and broker dispatch | `src/hlna/security/broker.py` | Keep as sole authorization point |
| Audit journal | `src/hlna/security/audit.py` | Keep; audit failure remains fail-closed |
| Calculator operation | `src/hlna/tools/calculator.py` | Preserve behavior; use as first registry entry |
| Current tool-call loop | `src/hlna/chat/service.py` | Refactor only the hard-coded schema/dispatch lookup |
| Built-in skills | `src/hlna/skills/catalog.py` | Keep until a later file-backed skill phase |
| Python IPC router/runtime | `src/hlna/app/ipc.py`, `src/hlna/app/host.py` | Add narrowly typed read-only catalog commands |
| Rust Tauri IPC gate | `desktop/app/src/main.rs` | Preserve surface restrictions; no arbitrary paths |
| Rust sidecar bridge | `desktop/host/src/lib.rs` | Preserve fixed process args and 1 MiB frame cap |
| Conversation history | `src/hlna/storage/conversations.py` | Keep separate from future user/project memory |

## 2. Current integration facts and constraints

- The model sees a single hard-coded calculator function schema when a calculator adapter is configured.
- `ChatService` maps the known calculator name to a trusted adapter; unknown tool names are not dispatched.
- The calculator creates a trusted `ActionRequest` with fixed `calculator.evaluate` identity and READ risk, then calls the broker.
- The broker's approval API is not a model tool. Keep it that way.
- The current built-in skill catalog is static, first-party Python data. It validates supported tool IDs but does not own handlers or permissions.
- The Tauri host forwards only commands permitted for the calling surface. Both desktop and overlay share one sidecar.
- Sidecar frames are capped at 1 MiB. New catalog payloads must be much smaller and explicitly bounded.
- Conversation SQLite is not a memory store; do not combine the schemas during Phase A.

## 3. Phase A: minimum safe registry/catalog

Phase A should migrate only the existing calculator, with no new capability, provider, external process, dependency, package installer or MCP server.

### Proposed modules

- `src/hlna/capabilities/definitions.py`: immutable typed `CapabilityDefinition`, `CapabilityOperation`, `SourceMetadata`, and resource/result limits. Use standard-library dataclasses and JSON schema data; do not add a validation framework solely for one tool.
- `src/hlna/capabilities/registry.py`: deterministic registration of host-created definitions and trusted handler bindings. Reject duplicate IDs/operations and unknown handler bindings. No dynamic imports.
- `src/hlna/capabilities/catalog.py`: passive metadata list/search/describe. It receives registry snapshots and never imports, probes, starts or calls handlers.
- `src/hlna/capabilities/dispatcher.py`: resolves a registered ID, validates bounded JSON arguments, constructs a host-owned `ActionRequest`, and calls the existing broker with the registered handler.
- `src/hlna/capabilities/builtins.py`: declares calculator metadata and binds its existing adapter. The calculator's AST evaluator remains unchanged.

These module names are proposals; preserve existing package conventions if source review finds a better fit.

### Phase A model interaction

For the first slice, retain the existing provider function-call contract for the calculator so the working chat path is not disrupted. Internally, route the function call through the registry/dispatcher. Do not yet add a model-facing generic `search_tools` function: a one-tool catalog does not justify another round trip or prompt tokens.

The catalog is exposed to the desktop as a read-only list/describe API. Later, when the library is large enough, add compact metadata search and schema-on-demand to the model loop.

### Suggested IPC commands

- `capabilities.list`: returns bounded metadata for built-in entries.
- `capabilities.describe`: accepts one stable ID and returns the bounded operation schema/requirements.

Both are read-only and passive. They do not return handler details, filesystem paths, approval tokens, secrets, or arbitrary package content. Surface authorization must explicitly permit only the intended surfaces.

## 4. Migration sequence

1. Add immutable typed definitions and deterministic registry unit tests.
2. Register calculator with its existing schema, source label, version, risk ceiling, and resource/result bounds.
3. Add dispatcher that builds the same `ActionRequest` fields as the existing calculator adapter and calls `CapabilityBroker.dispatch`.
4. Route the calculator adapter through the dispatcher; compare audit event identity and result behavior to the current path.
5. Replace the hard-coded tool schema reference with the registry's schema projection, preserving byte-for-byte equivalent provider schema where practical.
6. Add passive catalog list/describe functions and narrow IPC commands.
7. Update desktop UI only after the backend contract is stable; no visual redesign is part of this phase.
8. Run focused unit tests, full Python suite, Rust/Tauri CI, and packaged Windows smoke tests. Retain a reversible commit boundary.

## 5. Important existing design questions to resolve before implementation

### Interactive state and approvals

The calculator currently sets `interactive=True` in its trusted adapter and is permitted by a fixed policy. A general dispatcher must not accept an `interactive` flag from model arguments or capability metadata. The trusted invocation context supplies it. Unattended mission calls default to false. The existing broker then blocks ASK actions when unattended.

### Risk classification

The definition may declare a maximum risk ceiling for display/review, but the actual `ActionRequest.risk` must be derived from host-owned operation metadata and validated against a host policy ceiling. A manifest cannot lower its own risk or write policy.

### Argument and result bounds

Current `ActionRequest` validates JSON-compatible values but does not itself impose total serialized byte, nesting-depth, or collection-count caps. The dispatcher must add explicit limits before fingerprinting and before provider/history insertion. Calculator-specific bounds remain.

### Approval flow

The broker has exact, one-time approvals, but Phase A does not expose approval issuance to the model or generic tool loop. A future sensitive tool needs a separate host/UI approval lifecycle: create request, display canonical target and arguments, obtain user approval, mint token through trusted host, then dispatch that exact request once.

### Audit and failure behavior

Keep audit append before handler execution and fail closed if audit persistence fails. Add explicit audit tests for duplicate/unknown registry definitions and dispatcher denials. Never log raw secrets or full sensitive arguments.

## 6. Phase A acceptance tests

- Duplicate capability or operation IDs fail registration.
- Unknown handler bindings fail registration; no dynamic import path exists.
- Catalog list/search/describe do not invoke handlers or perform I/O.
- Catalog outputs are deterministic, paginated/bounded and omit internal handler references.
- Calculator provider schema and successful results remain compatible.
- Unknown model tool calls remain rejected.
- All calculator calls still pass through broker and create the same audit identity.
- Model-supplied risk, target, interactive state, approval token and handler are ignored/rejected.
- Oversized, deeply nested, non-finite and non-JSON arguments are rejected before fingerprinting.
- Oversized tool results/errors are not inserted into model context or persistent history.
- Cancellation, chat streaming, conversation persistence and overlay behavior remain unchanged.
- Desktop and overlay cannot invoke catalog mutation or filesystem/package operations.

## 7. Explicitly out of scope

No UI overhaul, skills marketplace, dynamic skill loading, memory schema, mission scheduler, MCP client, plugin runtime, arbitrary shell/code execution, multi-agent concurrency, or model benchmark is part of Phase A.

The HLNA UI remains a first-party design project. The visual direction and Helena Overlay character concept are tracked separately in `docs/design/HLNA_VISUAL_DIRECTION_AND_HELENA_OVERLAY.md`.

## 8. Go/no-go

Proceed with Phase A only after:
- The foundation decision is recorded (whether Row-Bot remains the underlying app base or is replaced/used selectively).
- Existing working Windows build is tagged/retained as a rollback point.
- The implementation branch is based on the current canonical main and does not merge draft research branches implicitly.
- Tests prove the broker remains the only capability invocation path.

**Recommendation:** Phase A is the smallest useful implementation step, but defer it until the broader foundation decision is resolved. Avoid adding a generic abstraction that is immediately thrown away if the base runtime changes.
