# HLNA extensible capability ecosystem

**Status:** Proposed architecture contract; implementation not started.  
**Scope:** Tool registry, discovery, invocation, external tool sources, and skill-to-tool integration.  
**Ownership:** HLNA owns the registry, catalog, permissions, UI, and execution lifecycle. External projects are implementation references, not product authorities.

## 1. Goals

HLNA should grow into a useful, extensible assistant with a large library of tools without loading every integration, schema, dependency, or background process all the time.

The design must:
- Make capabilities discoverable without exposing every full schema to the model on every turn.
- Support built-in capabilities first, then reviewed local packages and optional external providers.
- Keep the user in control of what is installed, enabled, configured, and authorized.
- Route every invocation through HLNA's existing capability broker.
- Keep the default installation lightweight and local-first.
- Make source, publisher, version, license, requested permissions, availability, and recent activity inspectable.
- Preserve one coherent assistant experience across desktop chat and Helena Overlay.

The interface is a first-party HLNA product surface. We may study interaction patterns elsewhere, but we are not adopting another project's UI or visual system as the HLNA UI foundation.

## 2. Non-goals for the first extensibility slice

- No public skill/tool marketplace.
- No automatic discovery or execution of arbitrary programs.
- No automatic installation of dependencies.
- No unreviewed MCP servers or plugins.
- No model-generated permission changes.
- No always-on agent pool or multi-agent fan-out.
- No arbitrary shell/Python execution.
- No tool manifest may grant its own permissions.
- No assumption that a process timeout or working-directory restriction is a sandbox.

## 3. Four separate host-owned interfaces

These are conceptual interfaces. Exact Rust/Python placement is subject to the foundation decision and source adoption proof-of-fit.

### 3.1 Capability Registry

The registry is the canonical inventory of known capability definitions and their trusted handler bindings.

A definition includes:
- Stable `tool_id` and `operation` identifiers.
- Human-readable name, short description, category and tags.
- Version and schema version.
- JSON input schema and bounded result contract.
- Source kind: builtin, local package, MCP server, or future connector.
- Source identity, publisher, revision/hash and license metadata.
- Required provider/configuration references.
- Declared risk classification and resource hints.
- Availability resolver identity (not arbitrary executable code from a manifest).
- A host-owned handler binding.

Only trusted host code registers handlers. Manifests, model output, skills and MCP servers cannot supply handler pointers or executable callbacks.

Duplicate IDs fail closed. Registry revisions change deterministically when definitions or trusted registrations change.

### 3.2 Capability Catalog

The catalog is a passive projection of registry and installation state for the UI and model.

It reports distinct states:
- discovered: metadata is known;
- installed: package/source is present;
- enabled: user has enabled it for use;
- configured: required local configuration exists;
- available: required provider/connection currently responds;
- authorized: the current action is allowed by policy (computed per invocation, never stored as a general enabled flag).

Catalog reads must not import arbitrary modules, start processes, contact external endpoints, or execute handlers. Availability checks are separate, bounded, cached observations and cannot authorize an action.

The catalog supports:
- Paginated UI listing with stable cursors/revisions.
- Metadata-only search over name, short description, category, tags, source label and parameter names.
- Small bounded result sets.
- Full schema retrieval only after a capability is selected.
- Explicit unavailable/configuration explanations that do not expose secrets or private paths.

Search ranking is only discovery assistance. A search result is never an execution grant.

### 3.3 Capability Policy

The existing `CapabilityBroker` and exact-match `PolicyEngine` remain the sole authorization authority.

Every invocation must:
1. Resolve a known immutable registry ID in the trusted host.
2. Validate arguments against the registered schema and size/depth limits.
3. Construct an `ActionRequest` using host-derived risk, target, workspace, mission and interactive state.
4. Call broker authorization immediately before the handler.
5. Dispatch only if the returned effect permits it.
6. Record the broker audit event and bounded outcome.

The model cannot choose risk, target identity, policy effect, approval token, approver identity, handler, or whether the request is interactive. A skill's `allowed-tools` field, MCP annotations, plugin claims and catalog metadata are descriptive only.

### 3.4 Capability Dispatcher

The dispatcher maps a validated, selected capability ID to its host-owned handler. It does not make policy decisions itself.

It enforces:
- Schema validation and canonical JSON argument representation.
- Input/result byte and nesting limits.
- Per-capability deadline and cancellation behavior.
- Idempotency classification where retries are possible.
- Safe error projection into model context.
- Audit correlation IDs and mission/task IDs.
- No arbitrary dynamic import based on model-supplied names.

## 4. Capability package manifest

A future local capability package may include a manifest similar to:

```yaml
schema_version: 1
id: example.read_notes
name: Read Notes
version: 1.0.0
description: Search a selected local notes collection.
source:
  kind: local
  publisher: Example Publisher
  license: Apache-2.0
operations:
  - id: search
    description: Search indexed notes in an approved collection.
    input_schema: schemas/search.json
    risk: read
requirements:
  providers: []
  configuration:
    - collection_id
permissions:
  requested:
    - notes.read
resources:
  max_result_bytes: 32768
  timeout_ms: 3000
```

This is an illustrative format, not a finalized standard. Manifest fields are claims to review, not capabilities granted to the package.

Rules:
- The host validates the manifest against a versioned schema.
- IDs are lowercase, stable, bounded and unique.
- Paths are relative to a canonical package root and cannot escape it.
- Files have strict per-file and aggregate byte limits.
- Publisher, source revision/hash, license and dependency closure are recorded.
- The manifest cannot name an arbitrary Python/Rust handler.
- Permission requests are presented for review and mapped to host-owned policy rules.
- Scripts and binaries are disabled by default and are not part of the first package format.
- Unknown schema versions or required fields fail closed; optional extension fields are namespaced and inert.

## 5. Capability lifecycle

1. **Discover:** obtain metadata from a trusted built-in catalog or explicitly selected source.
2. **Inspect:** show publisher/source, exact version/revision, license, files, dependencies, permissions, network/data use and resource requirements.
3. **Install:** copy or register the package under a host-managed root; verify hashes and path confinement.
4. **Review:** validate manifest/schema/dependencies and show requested capabilities.
5. **Enable:** user explicitly enables the capability; this does not bypass per-action policy.
6. **Configure:** user supplies required settings through trusted UI; secrets go into OS-backed secure storage, never package files or ordinary config.
7. **Discover for task:** metadata search selects a small set; retrieve full schemas only for selected candidates.
8. **Invoke:** host validates and broker-authorizes each action before dispatch.
9. **Observe:** record bounded success/failure, duration, source/version, and audit correlation.
10. **Update/disable/remove:** explicit actions; preserve audit history and remove derived indexes/cache entries as required.

An installed or enabled tool can still be unavailable or denied for a particular operation.

## 6. Model exposure and resource budget

- Default model request contains only the minimum core tools needed for the active task.
- Tool search is a compact metadata capability, not a list of every full JSON schema.
- Search returns a small top-N result set; a separate describe action returns the full schema for selected IDs.
- A tool call is then made through a narrow bridge, which resolves the host registry entry and broker.
- Cache tokenized metadata by registry revision; invalidate on definition/configuration changes.
- Prefer deterministic lexical/BM25 search initially. Embeddings are deferred until retrieval quality demonstrates a need.
- Keep one primary agent. Sequential tool execution is default.
- Optional parallel calls require explicit safe concurrency groups, deadlines, cancellation, idempotency rules and result-size budgets.
- No idle worker pool, continuous external probes, or background model calls by default.

## 7. External protocol and trust boundary

MCP is a protocol for connecting tools, not a permission system.

If an MCP client is later adopted:
- Prefer the official Rust `rmcp` SDK over a home-grown protocol implementation.
- Disable SDK default features and select only the required client transport.
- A local stdio server runs with the user's OS identity unless sandboxed; keep it disabled until Windows OS-level isolation has passed negative tests.
- Remote servers require explicit origin/publisher trust, data-sharing disclosure and credential handling.
- Do not inherit the whole user environment or pass secrets by default.
- Validate server identity, protocol version, schemas, names, argument/result sizes and reconnect behavior.
- Every MCP invocation becomes a normal HLNA capability request and passes through the broker.
- Server annotations, descriptions and requested scopes do not authorize operations.

No MCP runtime is approved for the first usable release.

## 8. UI ownership and interaction principles

HLNA owns the complete interface and visual language. Tool ecosystem UI should be designed specifically for HLNA's desktop and overlay rather than transplanted from Hermes, Row-Bot or an MCP client.

The UI should make these distinctions legible:
- Installed versus enabled versus configured versus currently available.
- Tool source and publisher.
- What the tool can access and what permission it is requesting.
- What is being proposed versus what is actually executing.
- Pending approval, running, completed, failed, paused and cancelled.
- What data is sent to a remote provider/server.
- Resource impact and whether a capability starts a separate process.

The desktop can host full library management, inspection, configuration and audit views. The compact Helena Overlay should show task-relevant activity and approval prompts without becoming a second settings application. Both surfaces share the same host authority and state.

## 9. Phased implementation gates

### Phase A — built-in registry/catalog only
- Define typed capability manifest/definition in the host.
- Move the calculator definition through the registry without changing its behavior.
- Add passive metadata listing/search and schema retrieval.
- Keep only calculator enabled and brokered.
- Add tests for duplicate IDs, schema validation, catalog passivity and default-deny.

### Phase B — file-backed declarative skills
- Adopt the Agent Skills `SKILL.md` package convention.
- Use a reviewed Rust parser behind a host wrapper with strict byte/count/path/symlink limits.
- Load instruction content progressively.
- Treat instructions as untrusted guidance; no executable scripts.
- Skill tool references must resolve only to already registered and authorized capability IDs.

### Phase C — reviewed local capability packages
- Add provenance/license/dependency inventory and explicit install/review/enable lifecycle.
- Only host-shipped handler adapters are allowed initially; packages cannot ship executable handlers.
- Add secure configuration storage and uninstall cleanup.

### Phase D — external MCP integrations
- Adopt `rmcp` only when there is a concrete integration need.
- Begin with one explicitly configured server and one transport.
- Complete process isolation, trust, credential and broker integration tests before enabling local servers.

### Phase E — optional advanced automation
- Add bounded mission execution, sequential workflows, explicit checkpoints and cancellation.
- Consider parallel specialist tasks only after measured resource and reliability evidence.
- Never make an unrestricted self-editing agent the default.

## 10. Acceptance criteria

The capability ecosystem is ready for a first public extension slice only when:
- Catalog search/listing cannot execute code or perform unbounded network probes.
- All IDs and schemas are validated and bounded.
- No manifest can create a handler or grant a permission.
- Every invocation is brokered and audited.
- Disabled/unavailable/unconfigured/denied are distinct.
- Approval tokens remain exact, short-lived and one-time.
- External tools are off by default.
- Results/errors are bounded before prompt/history insertion.
- Cancellation and process cleanup are verified.
- Windows installer and packaged runtime tests pass.
- UI clearly shows provenance, permissions, state and activity.
- The existing calculator, chat, conversation history and Helena Overlay remain functional throughout migration.
