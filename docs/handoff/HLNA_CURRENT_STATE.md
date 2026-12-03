# HLNA current engineering state

**Updated:** 3 December 2026
**Repository:** `joedanielmsn/Assistant_v2`
**Integration branch:** `integration/row-bot-v5.4.0`
**Latest merged feature:** PR [#6](https://github.com/joedanielmsn/Assistant_v2/pull/6), merge commit `62bf4aa`

## Verified state

- The user confirmed the updated Windows build works, including the Calculation skill flow. Earlier user confirmation covered sending a message, receiving a response and retaining conversations after restart.
- The tool-call loop is implemented in HLNA-owned Python. Only `calculator_evaluate` is exposed; calls are bounded to three rounds and four calls per response and dispatched through `CapabilityBroker`.
- The desktop has an opt-in Calculation skill from a versioned built-in catalog. It is static guidance, has visible provenance and a fixed supported tool ID, and does not add handlers or bypass policy.
- Unknown skill IDs fail before a worker starts or a user message is persisted. Unknown model tool names are not executed.
- The overlay shares the same core but currently does not offer skill selection. Microphone and screen capture remain off.
- PR #6 merged to `integration/row-bot-v5.4.0`. Both CI workflows passed: `Python and Rust unit tests` and `Tauri desktop host validation`.
- Local validation before merge: 106 Python unit tests, 10 Rust process-bridge tests, 5 Tauri command-surface tests and the Vite UI build passed. A host-level live test with the Calculation skill returned `437` and recorded one allowed calculator audit event.

## Recent commits

- `98067aa` — fixed blank Ollama responses and model thinking.
- `ffd90e3` — added brokered Ollama tool calls.
- `c5c401f` — added the opt-in first-party Calculation skill.
- `62bf4aa` — merged PR #6 into integration.

## Immediate next work

The next work is the reuse-first foundation comparison documented in [REUSE_FIRST_FOUNDATION_AND_SOURCE_ADOPTION_AUDIT_2026-12-03.md](../research/foundations/REUSE_FIRST_FOUNDATION_AND_SOURCE_ADOPTION_AUDIT_2026-12-03.md). Compare Hermes Agent + Desktop and Row-Bot v5.4.0 before implementing another HLNA-owned capability. The proposed system-information skill is paused until the foundation decision. Keep this user-verified Windows build intact while evaluating alternatives.

## Local worktree caution

The following local state was intentionally left uncommitted and must not be deleted or swept into another change without inspecting it:

- `desktop/app/Cargo.toml` has a local edit and `desktop/app/resources/python/.gitkeep` is deleted.
- `desktop/app/Cargo.lock` and `desktop/host/Cargo.lock` are untracked.
- `desktop/app/resources/python/` contains the staged CPython payload, generated runtime archive and manifest. The local NSIS/MSI installers were built from this payload.

The PowerShell runtime packager is subject to the machine's script execution policy. Do not weaken or bypass that policy. If packaging validation is needed, use an approved method and verify the resulting staged runtime through the existing Rust bridge test.


## Live repository state — 3 December 2026

- Canonical `main`: `078cd91777200374f7cdfc198e1df3938fe9e21b`.
- `integration/row-bot-v5.4.0`: `62bf4aa37f7af8f92963a9d5d8f0478ed5a99082`, two commits behind `main`.
- PR #5 remains open against the older integration branch. Its handoff additions overlap later documentation on `main`; inspect and reconcile before merge or closure.
- The current source-adoption audit is research-only. No application source was replaced or removed.


## Research progress — parser and memory proof-of-fit (3 December 2026)

- Compared the current SQLite conversation store with the planned memory architecture. The source currently persists conversations/messages only; it is not yet a user-memory implementation.
- FTS5 is the preferred first retrieval experiment, but it is not approved for production schema until the packaged Windows embedded CPython runtime passes an actual temporary virtual-table creation probe and migration/delete/backup/resource tests are designed.
- Compared Rust skill parser candidates. `aussierobots/turul-agent-skills` v0.1.4 at `104bc8d5c5d1540a221e010b4c77e7609311d41a` is the leading prototype candidate due to its small Rust-only parser closure and bounded/symlink-aware directory discovery. It is not approved as-is: Rust 1.94 MSRV, no per-file byte cap, and file symlink/resource enumeration gaps need wrapper controls.
- Govcraft `agent-skills` depends on `serde_yml 0.0.12`; Cersei's parser depends on deprecated `serde_yaml 0.9`; neither is selected.
- PR #10 separately proposes the narrow Row-Bot capability-search donor. Its Windows/Linux Python/Rust and Tauri host checks have completed successfully; it remains a separate draft PR and is not merged into `main`.
- PR #9 remains a draft research-only PR. Its latest documentation commits have no check runs reported; no application code, dependency, runtime or installer was changed by this research batch.


## Research progress — tool ecosystem and MCP integration (3 December 2026)

- Compared pinned Hermes and Row-Bot tool registry/catalog implementations against HLNA's actual brokered calculator and single built-in skill.
- HLNA currently has no general capability registry, external plugin runtime, MCP client or marketplace. The current broker is a default-deny policy boundary and must remain the sole authorization authority.
- Adopted design direction (research only): separate immutable registry definitions, passive bounded catalog/search, policy/broker, and dispatcher; expose full schemas on demand; keep execution sequential by default; show source/provenance/enablement/availability separately.
- Do not import Hermes/Row-Bot full registries or executors; their application coupling is too deep. Reuse catalog, passive metadata, bounded search and deferred-schema patterns only.
- Assessed official Rust MCP SDK `rmcp` at `eae4a0f275ac4ec5feaca2f06604c96d2808ff61`. It is the preferred future protocol implementation if a concrete integration is needed, but not adopted now. Disable default features if used; license provenance is mixed during the project's MIT-to-Apache transition. Local stdio servers remain disabled until OS-level isolation is validated.
- PR #9 remains draft/research-only; no application runtime, UI, dependency, installer or database schema changes have been made in this batch.


## Capability ecosystem architecture contract

- Added `docs/architecture/EXTENSIBLE_CAPABILITY_ECOSYSTEM.md` as the proposed HLNA-owned design for registry/catalog/policy/dispatcher, manifests, lifecycle, model exposure, trust boundaries, resource budgets and phased implementation.
- Explicitly preserves HLNA-owned UI/visual language; external research is for backend patterns and protocol SDKs only.
- Design only: no registry migration, parser, MCP runtime, installer, new dependency or UI code has been implemented.


## Capability Phase A source mapping

- Mapped current source to the proposed capability ecosystem. Existing broker, exact policy engine, audit sink, calculator, chat tool loop, built-in skills, Tauri surface gate and Rust sidecar bridge can be retained.
- Added `docs/architecture/CAPABILITY_ECOSYSTEM_SOURCE_MAPPING_AND_PHASE_A_PLAN.md` with proposed module boundaries, migration sequence, IPC list/describe contract and acceptance tests.
- Phase A is design-only and limited to moving the existing calculator behind a registry/dispatcher and passive catalog. No implementation changes have been made.
- Key gaps before implementation: dispatcher-level argument/result byte/depth bounds; trusted host-owned interactive state and risk; explicit future approval UI lifecycle.
- Foundation decision remains open; do not implement this abstraction until we know it will survive the base-runtime decision.


## Whole-foundation comparison — recommended direction

- Compared pinned Row-Bot and Hermes dependency declarations and desktop integration against HLNA's current working Windows foundation.
- Row-Bot has rich feature coverage but a broad mandatory application dependency set and large all-extras closure.
- Hermes uses more selective exact-pinned core dependencies and optional feature environments, but its Electron desktop is a separate large application (Node >=26) and does not fit HLNA's first-party Tauri/overlay UI direction.
- Current recommendation: keep HLNA's working Tauri/Rust host + Python sidecar + React/TS UI and capability broker. Use Hermes as primary donor for agent/skill/memory patterns, Row-Bot as secondary donor for mature feature implementations, and adopt standalone libraries/protocols where justified.
- This is a research recommendation only. No foundation replacement, app-source import, dependency change, or installer change was made. The existing Windows build remains the rollback baseline.


## Skills and adaptive-learning donor shortlist

- Hermes skill loader is the primary behavior-pattern donor for progressive disclosure and bounded discovery; Row-Bot skill subsystem is a secondary donor for provenance and lifecycle states.
- Hermes memory provider manager offers bounded provider/prefetch/egress patterns; Row-Bot memory evolution offers evidence/provenance/confidence/review concepts. Neither full subsystem is suitable as a drop-in.
- Recommended HLNA learning path: user-approved structured preferences and workflow episodes, local FTS5 retrieval first, review/edit/forget, feedback-based adaptation without mandatory fine-tuning.
- Detailed comparison is in audit section 28. No memory or skill runtime implementation/dependencies were changed.


## Agent loop and registry source review

- Hermes conversation loop is feature-rich but tightly coupled to Hermes provider/session/prompt/compaction/plugin layers; do not transplant it.
- Hermes registry contributes useful declarative tool metadata, availability, timeout/result caps and discovery-test patterns; avoid import-time registration.
- Row-Bot registry contributes fail-closed configuration, atomic revision-checked persistence and passive catalog snapshots.
- Row-Bot durable orchestration is a future donor for event/state-machine patterns, but multi-agent execution is deferred.
- No runtime code or dependencies changed. Full analysis: research audit section 29.
