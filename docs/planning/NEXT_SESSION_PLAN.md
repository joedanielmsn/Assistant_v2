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

## Active engineering batch — capability registry and memory v1 (4 December 2026)

Reconnaissance at the start of this batch found `main` and `integration/row-bot-v5.4.0` two commits apart and a queued capability-search branch with real, tested work. `integration/row-bot-v5.4.0` was fast-forwarded to `main`, and `reuse/rowbot-progressive-capability-search` was merged (vendored Row-Bot lexical ranker with provenance and Apache-2.0 licence copy, `skills.search` IPC, desktop skill search). Merging exposed a real gap: the Rust surface allowlist had not been updated for `skills.search`, so the command existed in Python and the UI but was blocked at the window boundary. The registry work below added it.

### Capability registry

`src/hlna/tools/registry.py` introduces `ToolSpec`/`ToolRegistry`. A capability is now declared once — identity, provider schema, risk, exact policy rule and handler — and the host derives the policy engine, the provider tool definitions and the brokered invocation path from that declaration. `ChatService` consumes a `Toolset` protocol instead of a calculator callback and still enforces three tool rounds and four calls per response. Arguments must match the declared schema exactly; unknown tools are never executed; unexpected handler exceptions are reported generically while the broker audit records the decision.

### Memory v1

`src/hlna/memory/store.py` adds `memory.sqlite3` (WAL, `synchronous = FULL`) beside conversations and audit:

- Kinds: `preference`, `fact`, `project`. User-authored only — the model has no memory-writing tool.
- Bounds: 2,000 entries, 1,000 characters, eight 32-character lowercase tags; overflow is an error, not silent eviction.
- Retrieval reuses the vendored lexical ranker (word forms, BM25-style scoring), no embeddings, no model call, no network, five results maximum.
- Prompt injection is labelled as data that may be outdated, is never instructions, and cannot grant capabilities; the final accuracy requirement still comes last. Recall runs only for the current user message.
- IPC: `memory.list`, `memory.search`, `memory.add`, `memory.update`, `memory.delete`, `memory.clear` — desktop surface only. The overlay cannot read or modify memory.
- Desktop UI: a Memory panel with add, list, delete and clear-all.

### Next cohesive batch

1. Read-only system-information capability registered through `ToolSpec` (allowlisted fields only; no identifiers, paths, process lists, environment values, shell or subprocess). This is now a small change instead of a three-file edit.
2. Memory follow-ups only with explicit review: user-approved model-proposed memories, supersession instead of silent overwrite, and retention rules. Do not add model-initiated writes without an approval flow.
3. Provider abstraction remains the largest structural gap: the registry shape makes a second provider cheaper, but session/model routing still needs a contract before code.

Local validation for this batch: 146 Python unit tests and the Rust host-policy suite. The Vite UI build is part of the same check. This is local Windows evidence, not GitHub Actions CI.

### Follow-up in the same batch — read-only system-information tool

The queued capability from the previous plan is now implemented through the registry: `system_information.read` returns only `os_family`, `os_release`, `os_version`, `architecture`, `python_version`, `implementation` and `logical_cpus`, with 64-character sanitized values. It takes no arguments; the registry rejects any argument before authorization. Usernames, hostnames, identifiers, network addresses, environment values, processes, installed software and paths are excluded, and the module imports only `os` and `platform` — no shell, subprocess, file or network access, asserted by a source-level test. The host default policy carries one exact `ALLOW` rule derived from the same `ToolSpec`, so deleting the rule blocks the tool and records a `block` audit event.

No UI or skill was added: the roadmap gate for this slice was schema and privacy soundness, and the tool is offered to the model the same way as the calculator. Registry validation was tightened as part of the work: a tool now either takes no arguments or declares every property as required, so exact-argument matching stays unambiguous.

Local validation after this follow-up: 155 Python unit tests, Rust host-policy suite, Vite UI build. Still local Windows evidence, not CI.

### Follow-up in the same batch — activity journal and permissions surface

Product direction confirmed by the user: finish every feature on the current testing device as a local-first product before any other machine or cloud work. Cloud providers are therefore explicitly deferred, and no provider abstraction is being built for a second provider yet.

Because missions and background work are the next step, the user must first be able to see what HLNA did and what it may do. Two read-only surfaces were added:

- `activity.list` projects the newest capability decisions from the existing append-only audit (`occurred_at`, `tool_id`, `operation`, `risk`, `effect`, `reason`, `mission_id`, `approved_by`). Fingerprints, request IDs, arguments and secrets are not exposed; the sink never stored arguments. The read is bounded to 1–200 rows and ordered by the monotonic sequence column. Storage triggers still reject `UPDATE`/`DELETE`, so the journal cannot be rewritten from the UI.
- `permissions.list` returns `ToolRegistry.describe()` — the declarations the broker actually enforces — without handlers or any invocation path. A tool without an exact rule stays blocked; the view cannot list its way into capability.

Both commands are desktop-only; the overlay remains denied. The Permissions panel also states the local-only data reality (conversations, memory, audit in the host data directory; no cloud provider).

Local validation: 157 Python unit tests, Rust host-policy suite (5), Rust process bridge (10), Vite UI build. The UI panels have not been visually inspected in a running app.

### Follow-up in the same batch — workspace-scoped read-only file access

Chosen order: give the assistant something real to act on (B) before building the mission runtime (A). Implemented in full:

- `WorkspaceGrants` (`workspace-roots.json`, atomic and strictly parsed) stores user-granted folders. Without a grant the tools cannot address any path. Relative paths, missing paths, non-folders, filesystem roots, UNC/network paths, duplicates and more than eight grants are refused.
- `workspace_files.list` and `workspace_files.read` are `ToolSpec` entries (risk `read`, exact rules), so every call is brokered and appears in the activity journal. Listing is capped at 200 entries; reading is UTF-8 only, at most 64 KiB, with a binary probe and a credential-filename denylist.
- Path containment is checked **after** resolution, so `..`, absolute paths, drive-qualified paths and symlinked escapes are all refused, and the error never echoes the absolute path. Tools return relative paths only, keeping machine paths out of model context.
- `workspace.list/add/remove` are desktop-only IPC; the overlay is denied, so the companion cannot grant itself file access.
- Desktop UI: a Workspace panel with add, list, revoke and an explicit statement of the read-only boundary.

Local validation: 172 Python unit tests, Rust host-policy suite (5), Rust process bridge (10), Vite UI build. Panels were not visually inspected in a running app.

### Next after this batch

1. Missions/tasks v1 (A) on top of these surfaces: persisted multi-step runs, bounded step and tool budgets, cancellable, resumable, with each step visible in the activity journal.
2. Memory follow-ups remain gated on review: user-approved model-proposed memories, supersession, retention.
3. Confirm GitHub Actions for each pushed batch; the Tauri workflow (installer build) is the slow one.
4. Voice and screen awareness stay deferred until missions are stable — hardware-heavy, and the current priority is a finished local product.
