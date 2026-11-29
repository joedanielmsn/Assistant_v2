# HLNA Runtime Performance & Resource Profile

**Status:** Research note; not an architecture decision  
**Updated:** 29 November 2026  
**Target order:** Windows first, then CachyOS/Linux KDE Wayland  
**Primary requirement:** Rich capability without noticeable runtime performance degradation. Installer size and disk footprint are secondary.

## 1. Evaluation rule

Do not equate a large installer with a slow application. Bundled runtimes, language interpreters, model support libraries and UI assets generally affect download/install/disk use; they do not necessarily remain active or consume meaningful CPU/RAM after launch.

Evaluate the actual runtime:
- cold start and time-to-ready;
- idle resident memory and CPU after settling;
- number of processes/threads and which are always alive;
- CPU wakeups/polling frequency and recurring subprocess launches;
- RAM/VRAM use when optional capabilities are inactive and active;
- responsiveness while local inference is running;
- effect of screen capture, indexing, voice and browser automation on gaming;
- concurrency, queueing, cancellation and shutdown behavior.

No reliable, apples-to-apples idle-memory or latency benchmarks were found in this source audit. Architectural observations below are not presented as measured performance claims. Before selecting a foundation, we should run the same benchmark protocol on a Windows machine and later on CachyOS.

## 2. Source-level runtime observations

### LaRuche — Rust node + Tauri shell

Source inspected:
- `laruche/laruche-bureau/src/main.rs`
- `laruche/laruche-node/src/main.rs`
- `laruche/laruche-node/src/background.rs`
- `laruche/laruche-essaim/src/abeilles/ordinateur.rs`
- workspace manifests at current inspected main revision.

Architecture:
- Native Tauri desktop shell opens the local node's own web UI.
- The node is a separate Rust process, serving the dashboard/API and hosting agent, memory, provider, skill, watcher and integration functionality.
- Computer-control dependencies (`enigo`, `xcap`, Windows UI Automation) are optional Cargo dependencies but enabled by default for the desktop-capable build. This increases binary/build dependency footprint, but does not itself imply continuous screen capture.
- Screen capture and mouse/keyboard control live in the computer tool implementation and are invoked through agent tool execution; no always-on capture loop was established in this audit.
- Camera support is compiled by default, but compilation alone does not establish active camera use.
- Node background activity includes system metrics refresh every 2 seconds, an Ollama HTTP heartbeat every 60 seconds, auth challenge cleanup every 30 seconds, and a memory consolidation/dedup task with a 6-hour default interval and a 10-minute first-run delay.
- The metrics loop refreshes CPU/memory, keeps bounded metric history and invokes `nvidia-smi` every 20 seconds when available. This is a candidate for a lower-frequency/opt-in or event-driven implementation if profiling shows measurable overhead.
- Tauri shell and node are separate processes; clean startup/shutdown supervision exists. The shell reuses an existing local node rather than launching a duplicate.

Performance interpretation:
- Strong candidate for low-overhead core execution because the agent/runtime is Rust rather than a separate Python service and the UI uses the system WebView.
- The persistent node is a deliberate always-running process while HLNA is open. It must be profiled for idle memory and polling cost.
- The two-second system metrics loop and periodic external GPU query are concrete optimization targets, not grounds to reject it without measurement.
- Screen-awareness policy can be enforced separately: no continuous capture by default; capture only on explicit user request or a clearly enabled, visible session.

### Sentient v3 — Electron shell + frozen Python engine

Source inspected:
- `desktop/package.json`
- `desktop/electron-builder.yml`
- `desktop/electron/main/index.ts`
- `desktop/electron/main/backend.ts`
- `sentient/app.py`
- `sentient/services.py`
- `sentient/voice/service.py`
- `sentient/memory/dreaming.py`.

Architecture:
- Electron desktop shell (Electron 44 in inspected package) supervises a separate frozen Python engine built with PyInstaller. User does not install Python separately.
- Engine starts as a loopback HTTP/WebSocket service with a per-launch bearer token, health checks, crash restart/backoff and process-tree shutdown.
- Composition root constructs memory, approvals, tasks, integrations, browser, sandbox, terminal, proactivity, voice, channels, notifications, backups and other services. Most are async service objects; they do not necessarily mean every feature is doing heavy work continuously.
- Voice providers are lazy: STT/TTS models are not loaded at app start unless `preload_on_start` is enabled. They load on first use/session or optional warm-up. Wake-word listening is a distinct configured mode and may keep audio/model processing active.
- Memory dreaming is scheduled on a 5-minute service tick, but the expensive consolidation work is bounded and only runs at configured idle/nightly times or on demand.
- Electron shell deliberately keeps the engine running when the app is hidden to tray; always-listening mode disables background throttling for the renderer.

Performance interpretation:
- Electron + Python engine is a larger baseline process stack than a single native shell/runtime, but it may be acceptable if measured responsiveness and resource use are good.
- Bundled frozen Python engine improves fresh-install reliability and removes a system Python prerequisite.
- The biggest avoidable performance costs are optional always-listening voice, background warm-up/preload, any continuous sensors and active scheduled/proactive work—not simply the number of installed packages.
- A fair comparison must measure the idle Electron renderer, engine and optional services separately, and compare voice disabled vs push-to-talk vs wake-word enabled.

### Conduit — single Tauri/Rust desktop process with optional connector subprocesses

Source inspected:
- `apps/desktop/src-tauri/src/main.rs`
- `apps/desktop/src-tauri/src/state.rs`
- `apps/desktop/src-tauri/src/workflows/scheduler.rs`
- Tauri and Cargo manifests.

Architecture:
- Tauri/Rust owns app state, provider transport, database, credentials, encryption, workflows, permissions and scheduler; frontend runs in system WebView.
- One Tokio runtime is created by the desktop process; the scheduler is one async task that sleeps until work is due and wakes on schedule changes (with a 60-second maximum heartbeat).
- Connector runtimes are managed separately and only needed when those connectors are used.
- Runtime creates Tokio worker threads with 16 MiB stack reservations; reserved virtual address space is not equivalent to 16 MiB of resident physical RAM per thread. Still worth measuring thread count/committed memory.
- No separate always-on Python agent daemon is required by the core app.

Performance interpretation:
- Architecturally attractive for a responsive desktop core and a small always-on process count.
- Its current product scope is a workspace, so adding voice, broad computer control, deeper memory and assistant routines adds code and background services. Those should remain lazy/opt-in where possible.
- Need benchmark UI responsiveness under concurrent workflow runs and connector activity; a native runtime alone does not guarantee it.

### Pan-Agent — Tauri shell + Go sidecar

Source inspected:
- `desktop/src-tauri/src/main.rs`
- `desktop/src-tauri/tauri.conf.json`
- `desktop/package.json`
- `internal/gateway/server.go`
- `internal/rag/watcher.go`
- `go.mod`.

Architecture:
- Tauri shell starts a bundled Go `pan-agent` sidecar on loopback and terminates it when the desktop app exits.
- The Go service owns API, SQLite, providers, RAG and integrations. RAG watcher polls every 5 seconds when configured; this decouples embedding from chat's write path, but can trigger background embedding work when messages arrive.
- Native Go sidecar is a modest process architecture in principle; no idle-memory measurements were established.

Performance interpretation:
- Worth retaining as a candidate for a simple, cross-platform native shell + single Go runtime.
- RAG should be configurable and idle when disabled; embedding work should be queued, bounded and never block chat streaming.
- Validate Go sidecar idle footprint and the actual embedding model's CPU/GPU cost separately.

### JARVIS — Tauri + Python backend

Source inspected earlier:
- Tauri 2 + React frontend, Python FastAPI backend and Windows agent; Python requirements include document processing, local voice and ONNX runtime.
- Its broad feature set is promising for Windows, but the current setup is manual and no packaged installer was established in the previous audit.

Performance interpretation:
- Python backend can be performant for orchestration, but bundled voice/document packages and background listeners need profiling.
- Voice and screen awareness must not be continuously active unless explicitly enabled.

### Toolcall-2B: same-size function-calling alternative

Toolcall-2B is an Apache-2.0 fine-tune of Qwen3.5-2B for tool routing. Its Q4_K_M GGUF is about 1.22 GB, close to the base Qwen3.5-2B weight footprint, so it is not a major memory reduction. Its author reports a BFCL v4 improvement over the base in a single reproducible harness, including stronger multi-turn categories. However, its refusal/irrelevance score is lower than the base (72.5 vs 77.9), and the quantized GGUFs have not been separately benchmarked. Treat it as a tool-call quality alternative, not a smaller model or a permission authority. See [LOCAL_AGENT_MODEL_COMPARISON.md](LOCAL_AGENT_MODEL_COMPARISON.md).

### BotPsy-0.8B: specialist-model candidate

BotPsy is a 0.8B Qwen3.5-derived function-calling model with published GGUF weights at about 0.53 GB (Q4_K_M) and 0.81 GB (Q8_0). Its publisher reports strong results for its size, and the Q4 GGUF remains close to BF16 on the reported tool benchmarks. The evaluation used llama.cpp on H100 hardware, so it is not evidence of performance on the reference RTX 3050.

BotPsy must run with thinking enabled and is best suited to low/medium difficulty English tasks. Its published limitations explicitly exclude personal information and sensitive use. It is therefore not a candidate for HLNA's general assistant model or private-memory workflows. It may be worth testing only as an optional generic low-risk tool router, with synthetic prompts, a local llama.cpp endpoint, external deterministic policy and no access to private context.

## 3. Cross-candidate conclusions

1. **The inference engine dominates many user-visible performance costs.** HLNA should own a provider abstraction and keep Ollama/llama.cpp replaceable. The desktop foundation should not force a particular model or inference backend.
2. **Keep optional features cold until requested.** Voice models, OCR/vision, browser runtimes, screen capture, camera, embeddings/indexers, connector processes and coding sandboxes should load on demand or only when the user enables them.
3. **No continuous screen capture by default.** Screen awareness needs an explicit visible state, pause/disable control, bounded capture cadence and a gaming/performance mode. Avoid polling the full desktop when no task needs it.
4. **Do not run a heavyweight wake-word/STT model by default.** Push-to-talk/dictation can be the default; wake-word is an explicit opt-in and should expose its CPU/RAM cost.
5. **Separate background task priority from interactive work.** Chat and user-directed actions take priority. Memory consolidation, indexing, backups and proactive jobs yield when the machine is busy or on battery.
6. **Avoid duplicate runtimes.** Reuse one local model service and shared process pools. Do not start a second Ollama, browser engine or Python runtime if an existing compatible instance can be reused safely.
7. **Package dependencies for clean installs, but keep runtime activation selective.** A large installer is acceptable; unnecessary always-running services are not.
8. **Resource-aware scheduling is a core feature.** Detect CPU, RAM, VRAM and power state; pause/defer low-priority tasks when gaming or under memory pressure. Never unload a model in the middle of an active request without an explicit policy.

## 4. Proposed benchmark protocol before foundation selection

Use the same Windows machine and build settings for each candidate, then repeat on CachyOS when available. Record OS, hardware, build commit, model/provider, power mode and background settings.

### Test states

| State | Duration | Measurements |
|---|---:|---|
| Cold launch | 5 launches | time to usable UI, time to ready API, failures |
| Settled idle | 10 min | per-process working set/private bytes, CPU average/peaks, thread count, wakeups if available |
| Chat streaming | 5 identical prompts | first-token latency, tokens/sec, UI frame responsiveness, CPU/RAM/VRAM |
| Tool action | 5 identical local actions | approval latency, action completion latency, CPU spikes |
| Background memory/indexing | 10 min | CPU/RAM, chat latency while work runs |
| Screen-awareness off/on | 5 min each | CPU/GPU, memory, frame-time impact, capture cadence |
| Voice push-to-talk/wake | 5 min each | idle CPU, active CPU, RAM/VRAM, time-to-first-transcript |
| Gaming load | 15 min | game FPS/frame-time baseline vs HLNA idle and each optional feature |

### Acceptance principles

- UI must remain responsive during inference and background tasks.
- Idle background CPU should be close to zero after settling, aside from low-frequency housekeeping.
- No repeated full-screen capture, model warm-up or embedding work when the corresponding feature is disabled.
- Optional capabilities must release model/device resources when stopped where practical.
- Background indexing/dreaming must yield to chat and gaming.
- Compare per-process memory and GPU use; do not compare installer size as a proxy.
- Establish concrete thresholds only after collecting a baseline on the actual hardware; do not invent pass/fail numbers in advance.

## 5. Candidate evaluation adjustment

The runtime architecture currently makes LaRuche and Conduit attractive for a native Rust core; Pan-Agent remains a useful Go alternative; Sentient remains strongest for approval/task behavior but carries Electron + Python process overhead. These are architectural hypotheses, not benchmark conclusions.

A promising hybrid is still:
- native Tauri shell + Rust-owned lifecycle/permissions;
- reusable assistant runtime and memory/task patterns;
- typed OS-specific action adapters;
- lazy voice, screen-awareness, browser and vision modules;
- optional isolated coding-agent runtime;
- HLNA-owned provider and resource scheduler.

Before choosing, compare the engineering cost of integrating these pieces against adapting one whole app. Do not copy AGPL components into HLNA until the intended HLNA distribution license and obligations have been reviewed.


## 6. Additional LaRuche runtime details
A deeper pass found that the default persistent memory backend is SQLite + FTS5 + semantic embeddings using an Ollama embedding model (nomic-embed-text by default). If Ollama is unavailable, a circuit breaker allows memory to fall back to FTS5, so the missing embedder does not continually block memory access. When enabled and active, embedding can add model memory and inference contention; treat it as a separately measurable optional workload. LaRuche's periodic memory consolidation defaults to six hours with a ten-minute startup delay and can be disabled by configuration. It also runs lightweight housekeeping loops for metrics, auth challenge cleanup, Ollama health, cron/watchers and task dispatch. Their exact aggregate idle cost is unknown and needs measurement.

This reinforces the performance rule: the model backend and optional embedding model can dominate the resource footprint more than the desktop shell. Consider reusing a single embedding model or turning semantic indexing off/deferred when resources are constrained.


## 3. Row-Bot — Python application with optional subsystem loading

Source inspected: application startup, pyproject.toml, learning capture/store, approval gate, shell tool, Developer sandbox runtime, and computer-use service.

Architecture and resource signals:
- Windows desktop packages an embedded Python application runtime and prebuilt frontend assets; Node is build-time only. Ollama is external, but Row-Bot can download and manage a pinned llama.cpp runtime on demand: CUDA 13 build+runtime about 606 MB, CUDA 12 about 710 MB, Vulkan about 38 MB, CPU about 25 MB. It loads one model at a time, estimates fit from VRAM/RAM/context, reserves 1 GB GPU memory, listens on authenticated loopback in offline mode, and stops after 30 minutes idle. The agent has a small-context profile for windows at or below 32K: only core tools/bridges are eagerly included, with other tools discovered through tool_search/tool_invoke and a smaller memory recall block. The Qwen3.5 family is recognized as tool-capable, though the 2B variant still needs an actual tool-use reliability test.
- The product is a Python agent/service with a React UI served through a desktop host (pywebview) or browser. The package is large, but the application has many optional extras and lazy imports.
- Learning hooks enqueue compact events. A background writer starts when work arrives, exits when idle, and does not keep a database connection open between batches.
- Memory extraction starts after five minutes idle and repeats every two hours, using the default chat model to process only changed conversation messages. It stops when the user returns and tracks the active local model so learning/training work can avoid GPU contention. Dream Cycle is enabled by default, checks every 30 minutes, and runs in a quiet 1–5 AM window. Both should be disabled or manual for low-power profiles.
- Local embeddings default to mxbai-large-v1 (about 675 MB) on CPU, with auto_unload=false; the provider is cached after first use. This is not VRAM load, but it can add RAM use. HLNA should use FTS-first or a smaller model and enable auto-unload.
- Local voice, browser, media, embedding and training dependencies are optional. They should not be loaded at startup unless explicitly selected.
- Agent child concurrency and iteration counts are bounded. HLNA should lower these further on modest hardware.
- Startup warms shared tools/knowledge graph/MCP imports, imports all channel adapters, starts the task/updater/catalog schedulers, refreshes plugins, and schedules app prewarming. HLNA should lazy-load disabled channels/plugins, skip prewarming until needed, and avoid starting empty schedulers in Low Power.
- Row-Bot has a local performance monitor: event-loop lag every 2 seconds, process RSS/VMS/thread count every 60 seconds, and Python object counts hourly on a worker thread. It is local-only diagnostics, not telemetry. No published numeric idle/active benchmarks were found; GPU VRAM is not sampled.
- Ordinary shell commands run on the host after approval. The separate Developer sandbox requires Docker/Podman and uses a shadow workspace plus diff import; it fails closed when the container runtime is unavailable. Its current container flags need explicit CPU/RAM/PID limits before reuse.
- Computer use is session-scoped and has a visible stop bar; the external CUA Driver integration is not a suitable no-telemetry final adapter.

Performance interpretation:
- Row-Bot is the strongest full-feature candidate, but its runtime footprint is unknown. Do not reject it based on its 434 MB Windows installer.
- Its idle-aware background work and optional subsystem architecture may support a low-power profile, but actual RSS/CPU/VRAM must be measured with a small local model.
- Set new conversations to Ask, not the upstream Auto default; avoid reviewer-model calls in the default profile.
- Disable personal-model training, continuous background reflection, CUA telemetry and host shell execution in the initial HLNA profile. Row-Bot's former 2B training tier is retired; local fine-tuning now requires at least 16 GB VRAM, so the known 4 GB VRAM system should use learned preferences/skills rather than weight updates.

## 4. PicoClaw — small Go agent backend

- README claims a sub-10 MB core footprint and sub-second startup, with a caveat that recent builds may use 10–20 MB. These are upstream claims, not independent measurements.
- It supports many providers/channels, MCP, cron, skills, subagents and an asynchronous procedural self-evolution loop.
- The evolution hot path records compact task cases without an LLM call; the cold path clusters repeated successful workflows and drafts skills using the same configured model provider. It can auto-apply internally accepted drafts in Apply mode; HLNA should require explicit user approval.
- The agent pipeline has a per-tool ToolApprover hook that receives the final tool name and argument map before dispatch. A process hook can connect this to a Rust-owned HLNA broker. If no approver is installed, the upstream HookManager defaults to allow, so HLNA must make the broker mandatory at startup.
- The Go runtime has no native desktop shell, and its built-in workspace guard is not process isolation. The exec guard does not recursively inspect child processes.
- Upstream main-branch activity was last observed 19 August 2026, with latest release 3 July 2026. Maintenance cadence must be rechecked before choosing it.

Performance interpretation:
- A promising small agent backend and learning reference, but not a complete desktop product.
- It may fit behind a Tauri shell and Rust broker if all tools pass through the mandatory approver and direct host shell/cron command paths are disabled or isolated.
- The small Go runtime does not include the local model's RAM/VRAM cost or necessarily represent the full build/dependency footprint.

## 5. Athen — native Rust/Tauri candidate

- Published latest Windows assets at inspection: NSIS executable about 26 MB and MSI about 39 MB; Linux AppImage about 114 MB. Latest release and main-branch activity observed 24 July 2026.
- The app supports Ollama and llama.cpp through localhost endpoints but does not bundle either model runtime.
- The app manifest enables bundled embedding support by default. The embedder loads lazily; model weights are downloaded only when selected and first used (documented tiers approximately 270 MB, 530 MB and 1.2 GB).
- Voice is an optional Pipecat telephony subsystem that provisions portable Python and installs its own packages on first use; it is not a demonstrated offline push-to-talk stack.
- Tokio worker count is capped to 2–4. Tray sensing and polling cadence still require profiling.
- Specialized approval gates exist for files, messaging and package installation, but generic MCP dispatch does not enforce its base-risk metadata in the inspected path. Shell execution can fall back to unsandboxed execution after sandbox failure.
- The published small binary claim is therefore not the whole HLNA install/runtime picture. The model runtime, embedding weights and optional voice dependencies must be counted separately.

Performance interpretation:
- The native Rust/Tauri shell is attractive, but its last observed release activity is stale and its security gaps block unchanged adoption.
- Athen remains a conditional candidate only if upstream maintenance resumes or HLNA is prepared to own a substantial security/feature fork.

## 6. Small-model agent strategy

The known local baseline is a Qwen3.5 2B Q4 model, currently configured at 16K. Row-Bot's readiness layer requires 32K for Agent Mode and 16K for Chat Only; its compact prompt profile at <=32K does not override this readiness threshold. The official Qwen3.5-2B card supports 262K native context, so a fixed 32K setting is within the model's native limit, but memory and latency must be tested on the 4 GB GPU. Third-party Q4_K_M estimates at 32K vary roughly 2.4–3.2 GB, so GPU headroom may be limited, especially during gaming.

- Row-Bot's small-context profile activates for context windows at or below 32K. At 32K it exposes core tools/bridges and progressively discovers the rest through tool_search/tool_invoke, rather than injecting the entire tool catalog. Its upstream test keeps the prompt/schema envelope below 36% of 32K and fits a synthetic 6K web result. This is evidence of prompt-budget engineering, not a live Qwen task benchmark. Its default local Auto target is 65K, so HLNA should use a fixed 32K context on this hardware if measured GPU headroom permits.
- Qwen3.5 is included in Row-Bot's tool-compatible model families, but the exact 2B variant still needs a focused reliability check on the user's Ollama setup.
- The official Qwen3.5-2B card reports BFCL-V4 43.6 and TAU2-Bench 48.8 in its agent benchmarks. These are useful but not evidence of reliable complex multi-step execution. A separate third-party benchmark reported 70/100 on a small tool-use category; its harness and sample are not directly comparable.
- A 2026 benchmark paper reports that tool-call accuracy for a 2B model dropped materially as the catalog grew from 1 to 119 tools; a high-recall retrieval method improved the 2B model by 16 percentage points, while a poor retriever did not help. This supports progressive tool discovery, but retrieval recall must be measured.
- Keep only the relevant few tools and concise schemas in each prompt. The model should discover additional tools by category and then call only the selected ones.
- Use deterministic code for routing, policy, approval, memory filtering, retries, idempotency and known workflows. The model should interpret intent and fill structured arguments, not decide what is safe.
- Use one active agent and one inference request at a time on Low Power. Do not load a separate planning model, tool model and reflection model concurrently.
- Keep memory retrieval bounded (a few relevant memories) and use FTS before embeddings. Keep the context window at the model's proven limit; reserve tokens for tool results and the final response.
- Add a resource-aware Gaming/Focus mode: suspend background inference, embedding/indexing, voice wake-word and screen awareness; stop or pause optional local model work when a game or high GPU load is detected. Never compete for GPU at the expense of foreground use. Use OS event signals and conservative sampling rather than a tight polling loop.
- Break complex work into small, checkpointed steps. If a task exceeds the 2B model's ability, offer an optional stronger local/cloud route rather than silently launching agent swarms.
- Row-Bot estimates tokens at roughly four characters per token and does not calibrate this estimate for local Ollama because its prompt_eval_count is cache-dependent. For a 32K local agent window, use the model's exact tokenizer where practical or retain a conservative safety reserve; measure the real initial prompt and tool-result budget.
- A specialized 2B tool-calling model may be evaluated as a replacement, but not loaded alongside the main model unless a real benchmark proves the gain justifies the memory cost.

Sources:
- Qwen3.5 2B third-party benchmark: https://openweightsbench.com/models/qwen3-5-2b
- Tool-catalog scaling and retrieval study: https://d2j16w31g89z0j.cloudfront.net/site/ictc2026/abs/H2-17.pdf
- Row-Bot small-context and progressive tool discovery: https://github.com/siddsachar/row-bot/blob/main/src/row_bot/agent.py
- Row-Bot supported model families: https://github.com/siddsachar/row-bot/blob/main/src/row_bot/models.py

## 7. Current resource evidence summary

| Candidate | Published package/footprint evidence | Runtime evidence | Current view |
|---|---|---|---|
| Row-Bot | Windows installer ~434 MB; Linux archive ~819 MB | Instrumentation exists; no comparable idle/active numbers found | Strong whole-app finalist; benchmark, do not reject by installer size |
| PicoClaw | README claims <10 MB core; caveat 10–20 MB recent builds | No independent benchmark; excludes model memory | Possible Go agent backend; no desktop shell |
| Athen | Windows NSIS ~26 MB/MSI ~39 MB; AppImage ~114 MB | 2–4 Tokio workers, but no independent idle/active measurements | Lightweight-native candidate; stale upstream and security blockers |
| LaRuche | Compact Tauri/Rust app + node service | Polling intervals and background jobs inspected; no independent RAM benchmark | Broad Rust candidate; broker replacement required |
| Hermes Agent | Bundled Windows MSIX/runtime | Large Python/Node/Electron architecture; no measured idle benchmark | Capability reference, not assumed foundation |



## Final Row-Bot v5.4.0 lifecycle and packaging update — 30 November 2026

The final recommendation is in [FINAL_FOUNDATION_AND_IMPLEMENTATION_BLUEPRINT.md](FINAL_FOUNDATION_AND_IMPLEMENTATION_BLUEPRINT.md). Source inspection of the current startup sequence confirms the Low Power adaptation must be more than a UI profile:

- Startup warms shared tools/knowledge graph/MCP imports, starts periodic and idle memory extraction, starts Dream Cycle, starts the Learning runner when enabled, starts updater and install-stat workers, starts workflow scheduling, schedules integration/model catalog refresh, discovers enabled MCP servers, imports every channel adapter, prewarms Apps, and schedules connection/cleanup/health/proactive work.
- Agent graph prewarm, local embedding prewarm, Apps prewarm and some recovery tasks are already separate background tasks. Channels only live-start when configured, but all adapter modules are imported at startup.
- Learning's capture writer is lazy and exits when idle, but Learning itself is on by default and its quiet-hours runner checks once a minute. 5.4's default model-call budget is 2M tokens/month; HLNA Low Power should set this to zero and preserve cheap capture.
- Install statistics are daily and enabled by default; remove them. CUA Driver telemetry is not disableable in the upstream integration; replace the integration rather than trying to configure it away.

The Windows release installer is about 434 MB, includes embedded Python and preinstalled packages, and needs no Python/Node/Git/Docker from the end user. Node 24.15.0 is a build-time requirement only. The native launcher uses pywebview; WebView2 Runtime must be detected and provisioned on clean Windows 10 edge cases. Linux package is about 819 MB, user-installed, browser-first, with optional native desktop and system browser dependencies.

These are architectural observations, not idle CPU/RAM measurements. No reliable apples-to-apples RSS/VRAM benchmark was found. The 32K Agent Mode readiness threshold and actual 4 GB GPU fit remain the main local-model performance gate.
