# Strategy override — reuse-first foundation decision (3 December 2026)

**This section is the current priority and supersedes older “next capability” instructions below until the foundation decision is made.**

HLNA's next work is a source-adoption proof-of-fit, not another custom capability. See [REUSE_FIRST_FOUNDATION_AND_SOURCE_ADOPTION_AUDIT_2026-12-03.md](../research/foundations/REUSE_FIRST_FOUNDATION_AND_SOURCE_ADOPTION_AUDIT_2026-12-03.md).

- Keep the user-verified Windows build intact as the fallback.
- Compare Hermes Agent + Desktop and Row-Bot v5.4.0 as whole-product candidates, with exact pinned revisions.
- Reassess LaRuche rather than treating it as the automatic fallback; the checked v1.7.0 LICENSE is MPL-2.0 and its recent activity/adoption evidence is limited.
- Inspect source-level tool execution, approval, OS isolation, memory, skills, local-only behaviour, dependency closure, licensing and resource costs.
- Do not implement the proposed system-information skill or expand custom memory, task, browser, voice or tool-loop infrastructure until the comparison is complete.
- Do not replace the installed app, change Ollama models/settings, or merge a foundation pivot before the replacement is proven and the decision is documented.

**Live Git state:** `main` is `078cd91777200374f7cdfc198e1df3938fe9e21b`; `integration/row-bot-v5.4.0` is `62bf4aa37f7af8f92963a9d5d8f0478ed5a99082` and is two commits behind main. PR #5 remains open against the older integration branch and overlaps later handoff documentation; reconcile it before merging or closing.

---

# HLNA — next engineering batch

**Repository:** joedanielmsn/Assistant_v2  
**Branches:** main and integration/row-bot-v5.4.0 must remain synchronized.  
**Latest verified CI before this planning update:** Python 3.13 unit suite 72/72 and Rust process bridge integration suite 8/8 passed on Windows and Linux (GitHub Actions run 47047786616).

## Completed foundation work

- Default-deny capability broker and append-only audit sink.
- Loopback-only Ollama adapter, SQLite persistence and chat orchestration.
- Bounded background chat, cooperative cancellation and safe deferred shutdown.
- Persistent non-secret host settings with schema migration and atomic writes.
- Strict versioned IPC command router and bounded stream registry.
- Provisional Tauri v2 + React/TypeScript + bundled Python sidecar process-boundary decision.
- Python sidecar entry point with readiness handshake, bounded JSONL framing, malformed-input recovery and EOF-driven host cleanup.
- Tauri-independent Rust process bridge with fixed-argument child launch, bounded stdout reader, handshake/request-ID validation, timeout fail-closed behavior, graceful/forced shutdown and process-level integration fixture.
- Windows and Linux GitHub Actions validation for the Python and Rust suites as recorded above.

## Product/UI direction now recorded

HLNA has two separate desktop surfaces sharing one backend:

1. **HLNA Desktop** — full chat/workspace application.
2. **Helena Overlay** — a compact, movable, resizable, always-on-top companion with independent visibility and lifecycle.

Both surfaces share one HLNA Core: model/provider sessions, conversations, memory, tools, settings, permissions and the same Rust-owned Python sidecar. Closing either surface must not implicitly close the other. A deliberate app-wide exit shuts down both and the core.

The approved visual direction is a semi-transparent liquid-glass desktop UI with a dark cosmic background and ARK-inspired metallic neon accents. The overlay uses Helena's intended “The One Who Waits” holographic appearance, compact by default, with natural idle and speech-synchronised animations. Include position persistence, adjustable size/intensity, hide/pause, click-through and explicit microphone/listening indicators. Listening and screen awareness remain off by default; reduced-motion and high-contrast/low-transparency fallbacks are required.

Detailed requirements: `docs/architecture/DUAL_SURFACE_DESKTOP_AND_HELENA_OVERLAY.md`. Tauri lifecycle, tray, per-window capability and shared-host implementation details: `docs/architecture/TAURI_DUAL_WINDOW_HOST_DESIGN.md`.

## Next proof milestone — dual-surface Tauri host shell

Build a small vertical proof, not the full polished UI:

1. Add a Tauri v2 host shell with two separately identified windows: `main` (HLNA Desktop) and `helena-overlay` (Helena Overlay).
2. Give each window its own visibility, focus, size/position and close behavior. Intercept close as hide, keep the other surface and shared core alive, and add a native tray menu to reopen either window or explicitly quit HLNA.
3. Keep one Rust-owned sidecar/backend instance and prove both windows can read/write the same conversation/model state without spawning duplicate runtimes.
4. Define a narrow typed command/event allowlist. Validate caller window identity and arguments in Rust; grant the overlay only the capabilities it needs. Do not expose shell/process execution to either WebView.
5. Resolve the packaged Python sidecar through fixed Tauri resource paths; do not depend on PATH or a system Python installation.
6. Add lifecycle tests for close-to-hide, tray reopen, both windows hidden, explicit app-wide shutdown, sidecar crash and cleanup. Add a shared-state integration check.
7. Freeze the existing Python sidecar with PyInstaller and compare one-folder vs one-file startup, size, reliability and licence obligations. Do not select a packaging mode without measurements.
8. Only after the dual-window/backend boundary passes review, implement the first usable chat surface and compact overlay interaction shell. Defer high-fidelity avatar animation until lifecycle, accessibility and resource impact are measured.

## Validation and delivery rules

- Run the smallest complete set of relevant automated checks for this milestone, plus CI on Windows/Linux where supported.
- Do not claim local Windows validation until the user supplies actual output or a real Windows execution environment was used. Label GitHub Actions as CI.
- Review window lifecycle, IPC permissions, shared state, failure recovery, accessibility, privacy and resource behavior before committing.
- Commit a cohesive milestone, then synchronize `main` and `integration/row-bot-v5.4.0` with fast-forward-only updates and verify both SHAs.
- At milestone end, give the user one grouped PowerShell validation command rather than repeated small commands.

## Current limitations

No Tauri host shell, two-window UI, frozen Python sidecar, installer, live Ollama end-to-end test or resource benchmark has been completed yet. Linux/CachyOS remains a future target; Windows is the active development platform.

## Active implementation milestone — Tauri dual-surface host

Initial host implementation is now in `desktop/app` with a static Vite frontend in `desktop/ui`:

- Two separately configured Tauri windows: `main` and `helena-overlay`.
- Helena starts hidden, compact, transparent and always-on-top; both windows have independent close-to-hide behavior.
- Native tray actions reopen either surface or explicitly quit HLNA.
- One Rust-managed `SidecarClient` is created from a fixed resource path when the packaged sidecar is present. No frontend-supplied executable path or shell API exists.
- Tauri commands derive caller identity from the injected `WebviewWindow`; the overlay has a narrower command allowlist.
- The Rust pipe request is dispatched on Tauri's blocking pool; a broken bridge is dropped and its shared offline status updated.
- Minimal desktop and overlay frontends exercise status and shared conversation-list calls when the sidecar is packaged.
- CI workflow added for Windows and Ubuntu to build the frontend, test host policy and check the Tauri crate.

**Known incomplete gate:** the frozen Python sidecar is not yet bundled. Until that packaging/licensing gate is completed, the app deliberately reports backend-offline instead of silently falling back to system Python. This implementation has not yet passed CI or a local Windows build.


## Active implementation status — Tauri host CI and sidecar packaging research (3 December 2026)

### Tauri host CI result

The dual-surface Tauri host workflow 47050468573 completed successfully:
- windows-latest: frontend dependency install, static UI build, host policy tests and Tauri cargo check all passed.
- ubuntu-24.04: the same four validation stages all passed.
- This is GitHub Actions CI, not a local Windows build or runtime validation.

The current committed host is in desktop/app and the UI in desktop/ui. The backend is still offline unless the expected packaged executable is present. The prior stale “no Tauri host shell” statements above should be read as superseded by the active implementation section below.

### Sidecar packaging direction

A source review of the currently implemented Python sidecar closure found no third-party Python imports: the runtime uses the Python standard library for SQLite, HTTP, JSONL IPC, threading and application logic. This is a source-level observation only; isolated import and packaged executable tests remain required.

For the Windows-first packaging proof, prefer the official CPython embeddable distribution over immediately adding PyInstaller:
- package an exact, hash-verified CPython embeddable runtime with a deterministic HLNA source archive;
- explicitly constrain module search paths through the embeddable ._pth file and do not enable pip/site;
- add a fixed-argument Rust spawn method so the host launches the packaged interpreter with a fixed module entry point and trusted app-data directory;
- bundle the interpreter/runtime files as Tauri resources (or a reviewed external binary wrapper), not as a frontend-controlled executable;
- include Python's applicable PSF licence and all required third-party notices;
- verify Microsoft C runtime handling, WebView2 recovery and clean-machine behavior.

PyInstaller remains a fallback only if measurements show that a single frozen executable materially improves deployment. It is not justified merely because Tauri examples often use it. The detailed decision and gates are in docs/architecture/DESKTOP_PROCESS_BOUNDARY_AND_LOCAL_IPC_DECISION.md.

### Next cohesive engineering batch — Windows packaged sidecar proof

1. Add a fixed-argument spawn API to desktop/host, preserving existing callers and ensuring no shell or untrusted argument source is possible.
2. Add a deterministic Windows runtime staging script with pinned CPython embeddable version, official source URL, SHA-256 verification, strict file allowlist and runtime provenance/licence manifest.
3. Package the HLNA source into a deterministic archive and construct the embeddable ._pth configuration without pip or site initialization.
4. Update the Tauri host to resolve the fixed packaged interpreter and module archive from the app resource directory; never consult PATH or system Python.
5. Add tests for paths with spaces/non-ASCII, Python absent from PATH, hostile environment variables, protocol handshake, request/response, malformed and oversized input, crash, shutdown and child reaping.
6. Update the Windows CI job to build the staged runtime from the pinned official archive, verify hashes and launch the actual packaged sidecar. Keep Linux host compile checks, but do not claim Linux sidecar packaging is complete.
7. Capture runtime size and startup/idle-memory measurements; review the exact CPython and included runtime notices before enabling installer packaging.
8. Only after the packaged-process proof passes, add the runtime files to NSIS/MSI bundle resources and move the UI from backend-offline to a live shared-core integration.

### Delivery gate

No local Windows validation has been performed for the current Tauri host. The next user validation request remains deferred until the complete packaged-sidecar milestone is implemented, CI-validated and committed. Then provide one grouped PowerShell command for local validation.


## Active engineering batch — Windows embedded Python runtime integration

### Implemented in commit 436e38eda437c4e6daa957bf94f47c9fdb840373

- Added a Rust bridge API for a trusted, fixed argument vector while retaining the existing executable spawn API.
- Updated the Windows Tauri host to launch the packaged CPython runtime using fixed `-I -S -B -m hlna.app.sidecar` arguments and the trusted app-data path.
- Added Tauri resource bundling for `desktop/app/resources/python/`.
- Added `scripts/package_windows_python_runtime.ps1`: pins CPython 3.14.10 x64, verifies the official archive SHA-256, stages the embeddable distribution and licence, creates the HLNA source ZIP, restricts Python's module search path, and emits a per-file SHA-256 manifest.
- The script smoke-tests the staged runtime using a temporary path with spaces and Unicode, hostile Python environment variables and an empty PATH; it verifies the JSONL ready handshake and EOF shutdown.
- Added a Rust integration test for the trusted argument-vector launch API.
- Windows-only runtime staging is added to the Tauri CI workflow; Linux host compilation/tests remain separate.

### Validation boundary

The new staging script has not yet run in CI at the time of this plan update. Do not describe the runtime as working until the Windows job completes. The smoke test starts the actual packaged interpreter but does not yet exercise a full Rust-to-packaged-Python request/response round trip. C-runtime/WebView2 clean-machine behavior, resource measurements and installer output remain unverified.

### Immediate next work

1. Fix any PowerShell/runtime packaging failures found by CI and re-run the complete Windows/Linux suites.
2. Add an integration test that starts the staged CPython executable through `SidecarClient`, sends a real command that does not require Ollama (for example conversation creation/listing), and checks the response and child cleanup.
3. Verify resource manifest hashes after staging and ensure the Tauri installer includes the complete runtime directory.
4. Capture runtime size, cold/warm startup and idle memory in CI; distinguish CI measurements from real-user-machine measurements.
5. Check Microsoft C runtime provisioning and WebView2 recovery on a clean Windows VM before installer release.
6. Only after these gates pass, enable the full live shared-backend UI workflow. Do not ask the user for local validation until the packaged-sidecar milestone is complete.


## Follow-up implementation — packaged runtime end-to-end proof

A Windows-only Rust integration test now starts the staged CPython executable through the same `SidecarClient` used by the desktop host. It creates a conversation and lists it back through the real JSONL protocol, then checks graceful child shutdown. The test skips only when no staged runtime exists; Windows CI stages the runtime before running it, so the CI execution is expected to exercise the real package.

The Python/Rust CI workflow now stages and smoke-tests the CPython runtime on Windows before the Rust bridge tests. The Tauri workflow separately stages the runtime before checking the app resource configuration.

The staging script cleanup path has been hardened so a failed smoke test terminates the child before disposing its process handle and restores PATH/Python environment variables even on failure.


### CI resource measurements

The Windows staging script now records the staged runtime payload size, cold-start time to the JSONL readiness frame, and one idle working-set sample in runtime-manifest.json. These are CI regression indicators only; they are not substitutes for measurements on a clean, representative Windows machine. The exact embedded Microsoft runtime DLL inventory and redistribution requirements remain a release gate.


### First CI performance sample (Windows runner)

The first packaged-runtime CI smoke test recorded:
- Cold process start to the JSONL ready handshake: **718.01 ms**
- Idle working-set sample after readiness: **28,078,080 bytes** (about 26.8 MiB)

These are single-sample GitHub-hosted Windows runner measurements, not product performance guarantees. The first runtime-size field was incorrectly calculated as zero because PowerShell's measurement was applied to the ordered manifest records rather than the staged file objects. The staging script now measures the actual staged files directly and fails if the result is zero. It also records the names of any bundled Microsoft runtime DLLs for licence and clean-machine review. Do not publish a runtime-size figure until the corrected CI run passes.


## Windows installer packaging gate added

- Tauri config now enables `bundle.windows.bundleVCRuntime=true`. The CPython embeddable package does not include the Microsoft C Runtime; Tauri bundler 2.10.0+ can place the Visual C++ runtime DLLs alongside MSI and NSIS installers.
- The Windows Tauri CI job now builds both NSIS and MSI installers using pinned Tauri CLI 2.12.1 after the runtime staging and app checks.
- CI installer build must pass before treating resource packaging as complete. The resulting installer contents still require inspection and a clean-machine install/start test, including WebView2 behavior.


### Corrected Windows runtime measurements and DLL inventory

The Windows CI run for commit 2deed66279b2d0a802249f7ec837d4a6cb553b37 completed the corrected staging and Rust integration test:
- Staged runtime payload: **24,553,108 bytes** (about 23.4 MiB).
- Cold start to ready handshake: **438.43 ms**.
- Idle working-set sample: **27,807,744 bytes** (about 26.5 MiB).
- Runtime DLL inventory: `vcruntime140.dll`, `vcruntime140_1.dll`.
- Rust-to-packaged-Python conversation create/list/cleanup integration test passed.

These are single-sample GitHub-hosted Windows measurements, not user-machine guarantees. The embeddable archive carries the two VC runtime DLLs, while Universal CRT availability and WebView2 remain clean-machine gates. Tauri MSI/NSIS bundling now also enables Visual C++ runtime inclusion.

## Active engineering batch — grounded assistant identity and model disclosure (3 December 2026)

The chat orchestration layer now injects an HLNA-owned system policy for every provider turn. It distinguishes the HLNA application identity from the configured Ollama model, passes the exact configured model label as quoted data, and explicitly prevents the assistant from inventing the underlying model family, parameter count, quantization, context window, benchmarks, integrations, memory behavior or live-access capabilities. Optional task-specific system context is retained but cannot replace the grounding policy. This is a prompt-level reliability measure, not a guarantee against every model hallucination; runtime facts must still come from host-owned APIs and UI state.

Targeted unit coverage verifies that the policy is always sent, that the configured model label is exact, and that optional context cannot remove the grounding requirements. The next implementation batch should add host-owned model profiles (Focused/Gaming), validated inference options and a safe model-switch lifecycle. Do not hard-code machine-specific model aliases as universal defaults; profiles should match installed models and degrade clearly when a profile is unavailable.

The first CI run caught two pre-existing chat-service assertions that expected the caller's optional system prompt to be the entire system message and assumed conversation history started at index zero. Updated those assertions to verify the mandatory HLNA policy plus optional context, with conversation history following the system message. The CI rerun is the acceptance gate for this correction.

## Active engineering utility — reproducible Ollama benchmark

Added scripts/benchmark_ollama_model.ps1 for later Windows model comparisons. It uses the same Ollama chat endpoint as HLNA, accepts an already-installed model, verifies the local loopback Ollama endpoint, never pulls or modifies models, and reports generated tokens, prompt tokens, chat generation tokens/second from Ollama eval_count/eval_duration, load time, total time and wall time. It also displays the provider's current /api/ps snapshot where available. The script explicitly avoids treating VRAM allocation as a complete GPU-utilisation measurement. Use the same prompt and run count for each candidate; the first run may include loading overhead.


## Ollama context-window measurement utility

Added `scripts/test_ollama_context_windows.ps1` to compare temporary Ollama `options.num_ctx` settings for an already-installed model. Defaults sweep 8K, 16K, 24K and 32K with one short-prompt run each, capped at 64 generated tokens. The script is loopback-only, does not pull models or edit Modelfiles, and records `/api/ps` context length, model/VRAM allocation, generation throughput and timing. A matching `/api/ps` context length is required to consider a requested setting confirmed.

**Measurement boundary:** this first pass checks context allocation and short-prompt throughput; it does not fill the context window, establish long-context quality, or guarantee stable operation at near-capacity. After selecting a stable allocation range, add a separate controlled long-prompt/capacity test. Do not infer total GPU utilization or total system memory from `/api/ps size_vram`.


## Active engineering batch — host-owned model profiles (3 December 2026)

A first host-owned model-profile layer is being introduced. The initial profiles define conservative inference defaults (Focused: 32K context; Gaming: 16K context) without hard-coding a model name or personal alias. The installed-model list remains authoritative for model availability, and the caller still supplies an explicit installed model identifier when starting chat.

The host validates the inference option allowlist and numeric bounds before provider requests. Profile changes are rejected while any chat stream is active, preventing concurrent turns from silently crossing a profile transition. This initial slice keeps profile selection in the live host process; durable profile/model assignment and a user-facing profile selector are follow-up work.


## Follow-up batch — persistent profile assignments

The model-profile layer now persists the active profile and per-profile Ollama model assignments in a dedicated, bounded, atomically replaced `model-profiles.json` file under the host-owned data directory. The profile store rejects malformed, duplicate-key, oversized, unknown-version and unknown-profile documents rather than silently resetting preferences.

A narrow `profiles.assign_model` IPC command verifies the requested model against the current Ollama installed-model list before saving it. Chat startup uses the model assigned to the active profile, checks that it remains installed, and fails clearly if it has been removed; it does not silently fall back to a different model. Profile selection and assignment remain blocked while chat streams are active. UI controls and a dedicated model lifecycle controller (unload/load and recovery policy) remain follow-up work.


## Follow-up batch — desktop model profile controls

The desktop surface now exposes the Focused/Gaming selector and installed-model picker through the Rust-owned command allowlist. The desktop can list/select profiles and assign an installed Ollama model to the active profile. Model assignment is saved when the user sends a message, while explicit profile changes are persisted immediately. If a previously assigned model is missing, the desktop asks the user to choose another installed model rather than silently falling back. The overlay remains unable to alter model/profile settings; it shares the active backend profile automatically.


## Follow-up batch — explicit model release during profile changes

The Ollama adapter now supports the documented local generate endpoint with `keep_alive: 0` to unload a model without downloading, deleting or modifying model files. The host tracks only model names it has actually started through its own chat service. When the active profile changes or its assigned model is replaced, the host releases those tracked models that are no longer selected. It deliberately does not unload arbitrary models that may belong to another Ollama client or application. If Ollama does not confirm unload, the profile/assignment change fails and the prior selection remains active. This is an explicit release mechanism, not automatic GPU/game detection.


## Follow-up implementation — compact interactive Helena overlay

The overlay now has a deliberately narrow, read-only profile view and uses the active profile's assigned, installed model. It can create/reuse a recent conversation in the shared SQLite store, send a text message, display streamed responses with speech-state animation, and stop its own active response. It cannot change profiles or model assignments. Microphone/listening remains off. A follow-up UI check should verify that concurrent desktop/overlay streams remain visually attributable and that the overlay's selected conversation semantics are clear.

## Active engineering batch — HLNA-owned model tool loop

The Ollama adapter now parses structured function calls and can round-trip assistant tool-call and tool-result messages. The trusted chat service offers only `calculator_evaluate`, dispatches it through the existing `CalculatorCapability` and `CapabilityBroker`, and bounds execution to three tool-call rounds and four calls per response. Unknown tool names are never executed. Tool calls/results remain ephemeral provider context; only the final user-facing reply is written to conversation history.

Focused mocked-provider tests cover serialization, full tool-result round trip, audit logging, policy denial and rejection of unknown tool names. A one-shot host-level live smoke against the already-resident local model invoked the brokered calculator once, recorded an allowed audit event and returned `437`. The user has since confirmed the updated installed build works; that confirms this user's flow, not tool-selection reliability across all local models.

### Active brain-feature slice — safe first-party skills

The desktop now exposes an opt-in, per-turn Calculation skill from a versioned built-in catalog. It displays provenance and brokered tool IDs, sends only catalog IDs through IPC, rejects unknown IDs before starting work, and adds static guidance without introducing executable skill files or new tool handlers. The overlay retains the shared chat path and sends no skill unless it gains an explicit selector.

Keep third-party skill imports disabled. Future skills must stay declarative, visibly sourced and explicitly bound to stable tool IDs; they must never execute skill-provided code, load arbitrary filesystem prompts, mint approvals or bypass the broker. The next capability slice should be a read-only system-information tool only after typed schemas, data minimization and exact broker policy coverage are designed and tested.

## Handoff update — user-verified core and merged tool/skill work (3 December 2026)

The user confirmed the updated Windows build works after the Calculation skill UI was added. This complements the earlier user confirmation of chat replies and conversation persistence after restart. A host-level live test also invoked the calculator through the selected skill, recorded one allowed broker event and returned `437`; the installed-app confirmation is the stronger end-to-end acceptance.

PR [#6](https://github.com/joedanielmsn/Assistant_v2/pull/6) merged into `integration/row-bot-v5.4.0` as `62bf4aa`. Both GitHub Actions checks passed: Python and Rust unit tests, and Tauri desktop host validation. This is CI evidence, separate from the user's Windows confirmation.

The source feature set now includes a bounded Ollama tool loop (three rounds, up to four calls per response) and an opt-in, per-turn, first-party Calculation skill. The skill is static guidance with visible provenance and a fixed tool ID; unknown skills/tools are rejected and every calculator execution remains brokered. The overlay shares the backend but does not yet expose skill selection.

### Next cohesive capability batch

Before adding another tool, inspect the current broker and roadmap, then define a minimal read-only system-information schema. Exclude usernames, hostnames, serial numbers, network identifiers, environment variables, process lists and filesystem paths. Do not query via PowerShell, shell, subprocess or arbitrary file reads. Add one typed host-owned capability with an exact default-deny policy rule, bounded output and audit coverage; keep it unavailable unless the policy explicitly allows it. Add focused tests for allowed fields, denied actions, malformed requests and data minimization. Revisit UI visibility only if the schema and policy are sound.

Current-state and copyable continuation notes are in [HLNA_CURRENT_STATE.md](../handoff/HLNA_CURRENT_STATE.md) and [STRONGER_AI_AGENT_PROMPT.md](../handoff/STRONGER_AI_AGENT_PROMPT.md).


## Immediate continuation — source-adoption proof-of-fit

1. Finish CI and review [PR #10 — Row-Bot capability search](https://github.com/joedanielmsn/Assistant_v2/pull/10). It is a narrow, direct code-reuse batch; do not merge until all Windows/Linux checks are green.
2. Keep the interface HLNA-owned. Do not prototype or adopt assistant-ui as the primary UI; use its pinned source only as an interaction/accessibility reference. Continue backend and non-UI source-adoption research without replacing HLNA's navigation, visual system or product surfaces.
3. Complete a module-level Row-Bot Learning extraction map (capture, redaction, store, proposal, evaluation and sandbox boundaries) and identify which modules can be reused without importing the full agent runtime.
4. Inspect Hermes skill-manager, skill-create and curator execution paths for model-call costs, script handling, security scans, reversible changes and Windows filesystem behaviour.
5. Produce one consolidated adopt/vendor/adapt/reject decision for the agent runtime, skill library, learning engine and memory; record the HLNA-owned UI boundary separately. Do not start system-info, memory or automation feature implementation until the reuse choices are settled.

No user-side command is currently required. Ask for a product decision only if the proof-of-fit indicates a meaningful architecture trade-off, such as migrating the renderer from vanilla TypeScript to React.


## Visual direction captured

- The user selected the supplied **HLNA Neon Space Assistant Interface** concept as the preferred visual reference, including its holographic Helena figure for the always-on overlay.
- Follow [HLNA Visual Direction and Helena Overlay](../design/HLNA_VISUAL_DIRECTION_AND_HELENA_OVERLAY.md). This is a visual direction record, not approval for microphone capture or background listening.
- Keep UI first-party; design the desktop and compact overlay as separate surfaces sharing backend state. Measure animation and rendering costs and provide reduced-effects/static fallbacks.


## Agent and adaptive-learning audit update

- Pinned source comparison now covers Hermes' agent loop/provider abstractions and Row-Bot's turn budgets, durable orchestration, Controlled Self-Evolution, knowledge graph and Dream Cycle.
- Do not import either complete agent runtime or Row-Bot's multi-agent orchestrator at this stage. Preserve the working HLNA tool loop while mapping selective budget, no-progress, cancellation and finalization improvements onto existing contracts.
- Design adaptive learning as user-approved proposals (memory correction, preference update, skill create/patch/consolidate) with preview, provenance, audit and rollback—not silent self-modification.
- Keep SQLite + lexical memory as the baseline; embeddings, graph expansion and idle refinement remain optional pending resource measurements.
- Next proof-of-fit should focus on exact dependency closures and security boundaries for a small skill package parser/validator and a minimal memory-provider contract, then reconcile these with the existing HLNA SQLite/IPC implementation before any import.


## Skill package proof-of-fit follow-up

- Row-Bot's `SKILL.md` parser and lifecycle were inspected at the pinned source revision. The package convention is reusable; its full Python skills module is not a drop-in.
- Do not add PyYAML or relax HLNA's isolated embedded Python flags to adopt it. Compare a maintained host-side Rust YAML parser with a strictly limited frontmatter format; never implement general YAML ad hoc.
- Define skill manifest, provenance, metadata-only search, explicit install/review/enable, path-constrained references, and host-owned tool authorization before implementing file-backed skills.
- Scripts remain disabled until a separate OS-isolation and approval design is complete.


## Controlled learning implementation boundary

- The pinned Row-Bot tests confirm its proposal lifecycle, including that a skill proposal does not mutate the skill library until explicitly approved and applied.
- HLNA's first learning implementation should be evidence-backed and proposal-only: correction/preference/workflow evidence → reviewable proposal → preview/diff → direct approval → validated apply → verification/audit/rollback.
- Generating a proposal must never mutate durable state. Skill proposals remain deferred until file-backed skill packages and trust/tool authority separation are implemented.


## Standards and memory-search follow-up

- Align the file-backed skill package with the Agent Skills `SKILL.md` convention (name/description frontmatter, Markdown body, optional references/assets/scripts) while keeping tool permissions host-owned and scripts disabled by default.
- Evaluate SQLite FTS5 as a local, no-separate-model retrieval index before embeddings. First verify feature support in the exact embedded SQLite runtime, then benchmark and test migrations/backup/deletion/fallback. Do not modify production schema until those checks pass.


## SQLite memory proof-of-fit update

- Existing `SQLiteConversationStore` stores conversation metadata/messages only; it is not a user-memory implementation. Preserve the current database as canonical authority.
- Evaluate FTS5 by actually creating a temporary virtual table in a disposable connection in the exact packaged Windows embedded CPython runtime. Do not rely solely on compile-option reporting.
- If supported, design a typed `memory_records` table and transactionally maintained FTS index; do not index raw conversations by default. Keep a deterministic lexical fallback.
- No production schema migration until packaged-runtime probe, transactional migration, backup/restore, delete/expiry consistency, and representative resource benchmarks pass.
- Track PR #10's Row-Bot capability-search donor separately; it is a narrow metadata-search integration proposal, not the whole foundation decision.


## Rust skill parser proof-of-fit update

- Leading prototype candidate is `aussierobots/turul-agent-skills` v0.1.4 at pinned commit `104bc8d5c5d1540a221e010b4c77e7609311d41a`; no adoption approved.
- Before use, verify Rust 1.94 MSRV against CI/package toolchains, add strict per-file/aggregate byte limits, reject symlinked `SKILL.md` and all resource escapes, and cap total skills/resources.
- Keep `allowed-tools` inert and scripts disabled; the host/broker remains the sole permission authority.
- Compare parser conformance fixtures and measure build closure/discovery cost before deciding between this crate and a lower-level maintained YAML parser.


## Tauri host-side parser integration boundary

- A Rust parser belongs at the trusted Tauri host boundary, not inside the Python sidecar launched with `-I -S -B`.
- Do not expose arbitrary filesystem paths through WebView IPC. Host-configured roots and canonical package IDs only.
- Host validates file/count/byte/path limits, returns typed metadata, and loads selected activation text under separate bounded requests. Tool permissions remain host-owned; `allowed-tools` is inert; scripts remain disabled.
- Bound activation payloads below the existing 1 MiB JSONL IPC frame limit. Keep parser behind an interface for replaceability.


## Tool ecosystem proof-of-fit update

- HLNA currently has one brokered calculator, one built-in skill, and no general registry/MCP/plugin runtime.
- Do not import Hermes/Row-Bot full registries or executors. Reuse patterns: central immutable definitions, passive catalog projection, persisted enablement, bounded metadata search, schema-on-demand, and source-aware status.
- Keep registry/catalog/policy/dispatcher separate. Existing HLNA broker remains sole authorization authority for every invocation.
- Sequential execution by default. Defer external MCP/plugin runtimes until process isolation, connection trust, schema validation and broker mediation have passed independent tests.
- Next: specify the versioned tool manifest and lifecycle, compare protocol-level MCP options only for concrete integration use cases, then create a minimal host-side catalog proof-of-fit without importing handlers or enabling new tools.


## MCP integration decision

- If/when a real MCP integration is required, prefer the official Rust `rmcp` SDK over a home-grown protocol implementation. Keep it out of the current foundation until a concrete use case exists.
- Disable default features and select client + one required transport only; verify exact license provenance and dependency closure.
- Local stdio servers remain disabled until Windows OS-level isolation is validated. Remote servers require explicit trust, origin, credential and data-sharing controls.
- MCP discovery/schema/annotations never grant permissions: every invocation becomes a host-owned capability request and passes through the existing HLNA broker.


## Capability ecosystem architecture contract

- Read `docs/architecture/EXTENSIBLE_CAPABILITY_ECOSYSTEM.md` before implementation.
- It is design-only: registry, passive catalog, broker and dispatcher remain separate; all invocations route through the existing broker.
- HLNA owns the entire UI and visual language. Reuse external backend/protocol patterns only, not their desktop UI.
- Next implementation planning should map the proposed interfaces to current source files and decide the smallest safe Phase A slice (calculator registry migration + passive catalog), with tests and no new external runtime/dependency.


## Source mapping and Phase A plan

- Review `docs/architecture/CAPABILITY_ECOSYSTEM_SOURCE_MAPPING_AND_PHASE_A_PLAN.md`.
- Preserve existing broker/policy/audit, calculator evaluator, chat stream loop, static skill catalog, Tauri surface restrictions and sidecar framing.
- Proposed Phase A only registers the existing calculator, routes it through a host-owned dispatcher, and adds passive bounded list/describe APIs. Do not add another model tool-search round trip while only one capability exists.
- Resolve trusted interactive context, host-derived risk, argument/result size/depth limits, audit failure behavior, and approval UI lifecycle before implementation.
- Do not start Phase A until the foundation decision and working-Windows rollback point are recorded.


## Revised foundation direction

- Current evidence favors retaining the working HLNA Tauri/Rust + Python sidecar + React/TS foundation rather than replacing it with the complete Row-Bot or Hermes application.
- Row-Bot offers broad feature donors but a large mandatory dependency base; Hermes has more selective dependency/feature packaging and strong agent/skill patterns, but its Electron desktop conflicts with HLNA's own Tauri shell and bespoke UI.
- Primary donor for agent/skill/memory patterns: Hermes. Secondary donor for mature feature implementations and operational patterns: Row-Bot. Reuse narrowly bounded components only after exact source/license/dependency/security review.
- Keep HLNA UI and Helena Overlay first-party. Preserve the existing broker as the authorization boundary. Keep one primary agent and on-demand skills/tools; heavy optional features separately packaged.
- Next: inventory Hermes/Row-Bot components by independently reusable boundaries and rank them by feature value, dependency delta, security risk, license clarity and migration effort. No whole-app replacement or merge without proof-of-fit.


## Skill and learning donor shortlist

- Use Hermes as primary reference for progressive skill loading and memory-provider operational controls; use Row-Bot as secondary reference for skill provenance/lifecycle and evidence-based memory evolution.
- Do not copy full skill or memory subsystems; both are coupled to their host application and dependency graphs.
- Design HLNA memory in stages: approved structured preferences, approved episodic workflow records, local FTS5 retrieval, review/edit/forget controls, then feedback-based adaptation. Keep transcript history separate.
- Do not silently promote inferred facts to trusted memory, auto-execute generated scripts, or require model-weight fine-tuning.
- Next: rank individually extractable source components with exact paths, licenses, dependency delta and tests; then finalize the first code slice after the foundation direction is accepted.


## Agent loop and tool registry donor findings

- Keep HLNA's existing chat/stream/cancel lifecycle; Hermes conversation loop is too coupled to transplant. Extract isolated retry, interruption and tool-round reliability ideas only.
- Evolve Phase A registry using Hermes ToolEntry metadata patterns (availability, timeout, result caps) and Row-Bot passive catalog/fail-closed persistence patterns. Keep explicit registration; no import-time executable discovery.
- Defer multi-agent orchestration and durable parent/child workflows. First harden one sequential agent with bounded tool calls, cancellation, recovery and resource budgets.
- Audit section 29 records exact pinned-source findings.
