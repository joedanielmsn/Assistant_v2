# Row-Bot Foundation, Security and Resource Audit

**Date:** 30 November 2026  
**Inspected release:** 5.4.0 (published 29 November 2026)  
**License:** Apache-2.0  
**Status:** Whole-assistant contender; no foundation selected and no code copied.

## Executive assessment

Row-Bot is now a serious whole-assistant candidate, not merely a feature reference. It is one of the closest existing products to HLNA's desired breadth: local models, memory, adaptive learning, skills, workflows, MCP, browser automation, computer use, offline voice options, channels, scheduling, subagents and a unified desktop/web interface.

Its package is large: the latest Windows installer is about 434 MB, Linux release archive about 819 MB and macOS installer about 651 MB. The user has said installer size is acceptable if runtime performance is good. These package sizes must therefore not be mistaken for runtime RAM/CPU usage.

The important unresolved question is runtime footprint. The project has explicit resource optimizations and performance probes, but this audit did not find trustworthy published idle/active RSS, CPU or VRAM measurements. Row-Bot must remain in the finalist comparison until it is benchmarked under a small local model and a low-resource profile.

**Current position:** Strongest broad, actively maintained whole-assistant candidate found in this research pass. It has a substantially more developed approval model and adaptive-learning system than Athen or PicoClaw. It is not ready for unchanged HLNA adoption because shell execution, optional Docker sandboxing, CUA integration, telemetry defaults and resource use need deliberate treatment.

## 1. Product breadth and packaging

- Upstream: https://github.com/siddsachar/row-bot
- Latest release at inspection: 5.4.0, 29 November 2026.
- Recent repository commits were also dated 29 November 2026, so it is actively maintained.
- License: Apache-2.0, verified from the repository LICENSE.
- Windows installer: approximately 434 MB.
- Linux release archive: approximately 819 MB.
- macOS installer: approximately 651 MB.
- The Windows installer is a self-contained per-user Inno Setup package with no internet downloads at install time. It bundles embedded Python and preinstalled packages; Node is build-time only. Ollama remains external/optional. Playwright Chromium is not bundled by default: Browser Automation uses installed Chrome/Edge or a user-selected Install/Repair download. Kokoro TTS model weights download on first use (about 170 MB). The CUA Driver is downloaded only after the user reads its telemetry disclosure and explicitly chooses Install/Repair; HLNA should replace this path.
- Linux is delivered as a self-contained XDG tarball with python-build-standalone, not a native AppImage/DEB/RPM installer. The bootstrapper requires curl, system python3, sha256sum and tar, verifies the release SHA256, and installs per-user without root. The Linux package defaults to browser/no-tray mode so desktop system libraries remain optional. Native window/tray and capture tools depend on optional GTK/Qt/platform libraries; this needs a CachyOS KDE validation and likely a dedicated native desktop adapter.
- Source setup uses Python 3.12/3.13, uv, Git and Node 24.15+. The packaged Windows app bundles its Python/Node application runtime and frontend assets, reducing fresh-install prerequisites.
- Windows desktop uses pywebview and a native host/tray surface. Linux can use a browser or native pywebview when the required GTK/Qt environment is available. CachyOS KDE should be tested with its Qt stack rather than assumed compatible.
- Local model support includes Ollama and other OpenAI-compatible/local backends. The Windows installer does not bundle Ollama or llama.cpp, but Row-Bot includes an in-app managed llama.cpp runtime that downloads a pinned build and model on demand; an existing Ollama server can still be connected.
- The agent has an explicit small-context profile for context windows at or below 32K. It keeps core tools and bridges in the prompt and exposes the rest through tool_search/tool_invoke, with smaller memory recall. The Qwen3.5 model family is included in the tool-compatible family list; the previously tested 2B variant is not listed as a separate size, so actual 2B tool reliability still needs a focused test.
- Agent Mode currently requires at least 32,000 context tokens; Chat Only requires 16,384. The user's existing 16K Ollama setting would therefore be Chat Only, not agent/tool mode. Set a fixed 32K context for Agent Mode rather than Auto: Row-Bot's local Auto target is 65K, which would add unnecessary KV-cache cost on a 4 GB GPU. This is enforced by `providers/readiness.py` (`AGENT_MODE_MIN_CONTEXT=32_000`, `CHAT_ONLY_MIN_CONTEXT=16_384`), even though `agent.py` has a compact prompt profile for contexts at or below 32K. The compact prompt profile does not override the separate readiness gate.
- At 32K, Row-Bot activates its small-context profile: core tools and bridges only, other tools through tool_search/tool_invoke, one-line tool-guide index with full guides loaded on demand, at most three recalled memories, and no dynamic self-knowledge block. This is the right basis for an HLNA low-power profile. Its upstream acceptance test measures the real prepared system prompt plus bound schemas below 36% of the 32K window and successfully prepares a synthetic 6K-token web-page result. This proves the prompt-pruning path has useful headroom in the test harness; it does not prove Qwen3.5-2B task quality, live Ollama speed or GPU fit.
- The small-context prompt builder also sends TASKS and MEMORY guidance only when their tools are bound and omits the ABILITIES section; full guides are loaded on demand. Agent child-context packing supports focused/recent/full/empty/resume modes with a bounded token budget.
- Context sizing is approximate: Row-Bot estimates about four characters per token and learns per-provider calibration factors from reported usage, but explicitly disables calibration for Ollama because Ollama's prompt_eval_count reflects uncached tokens only. Code/JSON and model-specific tokenization can differ. HLNA should use a Qwen tokenizer or a conservative fixed reserve and measure actual 32K prompt size before lowering the minimum.
- A historical issue reported 30K+ initial prompts on the general Agent profile because it inherited many tool schemas, skills and profile rules. The small-context profile and focused profiles are the upstream mitigation, but the actual prompt size with HLNA's selected tools must be measured before relying on a 32K window.
- The official Qwen3.5-2B model card documents native 262,144 context and tool-use support, and Ollama's Qwen3.5 page lists the 2B model. That makes a fixed 32K context technically plausible, but memory/latency on the user's 4 GB GPU must be tested; partial CPU offload may be necessary. Third-party VRAM estimates for Q4_K_M at 32K vary materially (roughly 2.4–3.2 GB including different runtime assumptions). Treat these as planning estimates only: a 4 GB laptop GPU may have little headroom left for the desktop compositor or a game. The Qwen model card's 262K native limit is not a recommendation to allocate that much context on this machine. Qwen3.5-2B defaults to non-thinking mode, which is preferable for the low-power profile. Row-Bot's current reasoning controls support provider-default, on/off, effort and token-budget selections; Low Power should keep Qwen3.5 at provider default or explicitly Off rather than enabling extended reasoning.
- Features include multi-provider chat, tool calling, MCP, plugin tools, browser automation, computer use, local/offline speech options, channels, tasks and schedules, multi-agent workflows, workspace/developer tools, memory, knowledge graph, learning and skill management.

### Managed local inference runtime

This is one of Row-Bot's strongest resource-management features:

- The app can download an official ggml-org llama.cpp build only after the person selects Download. The build is pinned to a specific upstream revision, with each asset's name, size and SHA-256 recorded in source.
- Windows options include CUDA 13, CUDA 12, Vulkan and CPU builds. At the inspected revision, the CUDA 13 binary plus runtime archive total about 606 MB; CUDA 12 about 710 MB; Vulkan about 38 MB; CPU about 25 MB. These are optional first-use downloads, not part of the 434 MB installer.
- Model files are pinned to a Hugging Face revision, exact filename, size and SHA-256. Downloads resume after interruption and are accepted only after size and checksum verification. The download path restricts HTTPS hosts, checks addresses, sends no credentials and never uses a Hugging Face token.
- The hardware selector estimates model memory from file size, VRAM, context cache, KV-cache precision and compute buffers. It reserves 1 GB of GPU memory and relies on llama.cpp's automatic layer fitting to move layers to CPU when necessary. The documented CPU recommendation is up to 4B with 16 GB RAM and up to 9B with 32 GB RAM.
- The current managed catalog offers Qwen3.5 4B/9B and newer larger variants, not the user's previously tested 2B model. The existing Ollama connection can still use that 2B model; HLNA could also add a smaller 2B GGUF to its own managed catalog.
- One router-mode llama-server process serves models by catalog ID, with one model loaded at a time and parallelism set to one. The context is chosen for the detected hardware; KV cache is q8_0 and the prompt cache is capped at 2 GB.
- The server listens only on 127.0.0.1, uses an OS-selected free port, runs offline with no WebUI/tools/agent/MCP, and receives a random API key through its environment rather than command line or disk.
- On Windows a kill-on-close Job Object owns the server and its child processes. On Linux/macOS a process group and process ledger provide cleanup. A health monitor checks every five seconds.
- After 30 minutes without a request, the server stops completely and releases GPU memory. Learning can request an immediate release; chat has priority, and background model starts are refused while the learning training lease holds the GPU.

**HLNA implication:** This is a very good reference for the shared inference service: one model server, one loaded model, hardware-aware context/memory fitting, lazy model/runtime downloads, loopback-only offline operation, process-tree ownership and idle shutdown. For HLNA, make the idle timeout configurable and shorter in Low Power. Keep Ollama as the preferred existing-provider option and use the managed llama.cpp server as the self-contained fallback.

## 2. Approval and tool-policy architecture

### Central action gate

- Agent tool construction gathers built-in and external tools, plus a destructive/approval-required tool-name set.
- Mutating tools in that set are wrapped by a shared interrupt gate. The wrapper covers synchronous and asynchronous execution.
- The approval card includes the tool identity, readable label, action description and supplied arguments. MCP cards render the fields sent to the external app.
- Approval answers are associated with an action question identity. For MCP, the displayed fields are derived from the exact call arguments; a changed call should produce a different approval description/question.
- Read-only actions can run without interruption. Block removes destructive tools from the offered graph and refuses direct calls.
- MCP tool metadata includes destructive/effect classification, per-tool approval overrides and explicit run-without-asking exceptions. Unknown effects are locked and require approval; this is a strong fail-closed default for unknown MCP tools.
- Plugin and app tools have source/parent identity so access can be scoped by app, plugin and tool.
- Per-profile tool authority is enforced outside approval wrappers, including tools invoked through progressive discovery. Disallowed tools are refused rather than merely hidden from the model.
- Approval decisions and outcomes are recorded in activity history and can feed the learning subsystem without participating in the decision itself.

### Approval levels and important default

The levels are Block, Ask, Auto and Hands-off:

- Block refuses changes.
- Ask requires the person to approve each change.
- Auto asks a reviewer model first and escalates uncertain actions to the person.
- Hands-off allows actions without asking, except explicitly person-only risk classes.

The one-time confirmation dialog for Hands-off is a useful safeguard; the agent cannot turn it on itself, and shared channel conversations are capped at Auto.

**Important default nuance:** The fallback approval mode is Ask, but new conversations use the last level the person chose and default to Auto until they choose one. HLNA should explicitly set new conversations to Ask, not inherit this default. Auto also incurs reviewer-model calls and should not be used as a resource-saving default.

Person-only classes include actions such as posting/sending in the user's name, installing system software, enabling security capabilities and calendar actions that notify guests. These cannot be approved by the Auto reviewer alone.

### Unattended execution

- Workflow and chat tool gates share the same approval mechanism.
- Background workflows carry approval mode and can pause when an approver is available.
- When no person is available, the approval result is refused rather than silently treated as consent.
- Hands-off is a user-selected mode, not an agent-settable profile/workflow setting.
- Shared channel conversations cannot inherit Hands-off.

**Assessment:** This is one of the strongest reusable approval UX and policy implementations found. It is not an OS security boundary: it is in-process application policy and must be paired with process isolation for untrusted code.

## 3. MCP, plugins and untrusted data

- MCP client support is disabled by default (`enabled=false`, empty server map), and the parent MCP tool is also disabled by default.
- For stdio servers, Row-Bot can install private portable Node.js LTS and uv/uvx runtimes into its own data directory. Docker remains an unmanaged external prerequisite. Playwright browser dependencies can also be installed on demand.
- Managed runtime downloads use explicit HTTPS plans, pinned size and SHA-256, strict archive entry/size/time limits, path traversal checks and staged extraction. This is a strong fresh-install and supply-chain pattern.
- Generic MCP stdio servers are launched as ordinary host subprocesses through the MCP SDK. Environment inheritance is opt-in by named variable, which limits accidental secret exposure. Plugin-owned Python MCP servers get stronger process hygiene: a private per-plugin Python environment with hash-pinned wheels and no host fallback, source/environment revision binding, isolated interpreter flags, a Windows Job Object or Linux process group, and user enablement plus explicit acceptance of the tool catalog. The plugin worker source explicitly states that this process boundary is not an OS filesystem/network sandbox. Neither generic nor plugin-owned MCP processes are contained from the host user's filesystem/network privileges. Approval of individual tool calls does not contain code running inside a server at startup or between calls. HLNA should launch all stdio MCP servers in the same fail-closed OS sandbox used for other untrusted extensions.

- MCP tools are discovered into a local catalog and classified by annotations, declared effects and configuration overrides.
- Unknown MCP effects are locked and require approval. A tool can be explicitly configured to run without asking, but this should be visible and scoped.
- External MCP tools are included in the shared destructive-name set when approval is required, then wrapped by the same action gate as built-in tools.
- The tool profile policy is applied after tool collection and again at dispatch, so a tool omitted from the current profile cannot simply be invoked directly.
- Tool results and external content are treated as untrusted and fenced in the agent context. This is a useful prompt-injection mitigation, not a complete guarantee against malicious content.
- HLNA should retain default-untrusted MCP servers, require per-tool approval for mutations, and keep external data provenance through memory and subagent boundaries.

## 4. Local API and desktop trust boundary

Row-Bot's local application server is more carefully protected than a plain localhost FastAPI service:

- Desktop access defaults to localhost-only: allowed hosts are localhost, 127.0.0.1 and ::1; the durable route setting defaults to LOCAL_ONLY and the default listen host is 127.0.0.1.
- LAN listening, Tailscale, reverse proxies and public tunnels are separate, explicit remote-access routes. LAN HTTP is clearly labelled unencrypted and still requires authentication. Remote access should remain disabled in HLNA by default.
- The ASGI AccessMiddleware checks host/origin provenance and authenticates session cookies through AccessService. Invalid or unavailable authentication fails closed. It also revalidates long-lived WebSocket access at short intervals.
- Sessions are device-bound, revocable and time-limited. The access service validates signed session tokens against stored verifiers and device revocation state. Cookies are handled by a dedicated cookie manager rather than exposing credentials to the UI.
- The desktop API has a separate ClientSecurity layer: bounded sessions, nonce proofs, CSRF/origin binding, rate limits, authenticated replay cursors and short-lived native-document attestations.
- Native grants bind to the exact app instance, window ID/epoch, session and policy revision. They expire and are revalidated for every effect; changing tool/MCP/plugin policy invalidates an old grant.
- The policy snapshot HMAC covers native tool policy, plugin manifests/configuration/registrations and MCP server/tool policy. MCP discovery alone does not authorize a call.
- Approval grants such as "Allow in this chat" are scoped to one conversation and one action kind, kept in memory, and expire at turn/chat end or restart. Sending, posting, inviting, sharing, deleting, paying, publishing, permission and private-data actions remain per-action approvals.

**Assessment:** This is a strong reference for the HLNA desktop/API trust boundary and policy-bound approval sessions. It is still application-level authorization, not process isolation; retain a separate OS sandbox for arbitrary code.

## 5. Shell execution and sandbox boundaries

### Ordinary shell tool

- The general run_command tool classifies commands, blocks selected dangerous patterns, checks for access to private Row-Bot data paths and requests approval for non-safe commands.
- After approval it executes in a persistent host shell session. This path is not an OS sandbox.
- Background process start also asks, validates environment variables and tracks process ownership, but still launches host processes.
- Approval reduces accidental execution risk but does not contain a malicious or mistaken command after it has been approved.
- For HLNA, do not treat the ordinary shell classifier as a sandbox. Disable host shell by default or route it through a strict sandbox/broker. Keep explicit user-run terminal actions distinct from model-originated commands.

### Developer workspace sandbox

- A separate Developer sandbox can use Docker or Podman.
- It makes a shadow copy of the selected workspace, executes against that copy, records changed files as patches, and imports changes through a reviewable diff workflow.
- Network is off when configured off. If network access is enabled, the sandbox is placed behind an egress gate; if the gate cannot start, it runs offline rather than silently using Docker's default network.
- If Docker/Podman is missing or unavailable, the sandbox reports unavailable and returns a failed execution result. It does not silently fall back to host execution. This is a valuable fail-closed pattern.
- The sandbox is not available inside the official application container; it expects a host Docker/Podman engine.
- The inspected Docker create arguments drop NET_RAW and constrain network mode, but do not add explicit CPU, memory or PID limits, do not explicitly select a non-root user, and do not drop all capabilities. These need hardening before HLNA relies on it for resource and security isolation.
- The container image must already exist locally; Row-Bot does not auto-pull it during command execution. This avoids surprise credential/network behavior but complicates fresh installs.

**HLNA implication:** Reuse the shadow-workspace/diff-import workflow conceptually. For actual isolation, use a native Windows AppContainer/Job Object backend and a Linux Landlock/seccomp/cgroup or microVM backend where supported. Fail closed if the chosen backend is unavailable. Add explicit resource caps and no-network-by-default.

## 6. Privacy and telemetry

- Row-Bot has an install-count feature enabled by default. Its documented payload is limited to a random installation identifier, app version and OS; it sends on first start and at most once per day. It does not include prompts, files, tools, models, account, machine name or location. The user can turn it off in Settings and request deletion of the installation record.
- For HLNA, even this minimal product telemetry is out of scope. Set the collector URL empty or remove the module and its settings; add a test that fails if any telemetry endpoint is introduced.
- Row-Bot explicitly disables ONNX Runtime telemetry events before creating voice model sessions on Windows. Its separate training engine sets environment switches to disable Hugging Face, Unsloth, TRL and experiment-tracking telemetry, and runs under a network guard. These are useful privacy engineering patterns.
- The external CUA Driver's own telemetry disclosure remains separate and is not neutralized by the above. HLNA should replace that integration rather than rely on a preference switch.

## 7. Computer use and screen access

- Computer use is a separate CUA Driver session. The service requires the driver's notice/permission to be accepted before starting.
- The UI displays an active session bar and a visible Stop action. The session tracks a selected window, foreground state and cancellation.
- The policy layer classifies consequential actions such as payments, bookings, sending, deletion, account changes and system settings using accessible control labels, window context and text.
- This is a useful UX and action-classification reference, but it is still heuristic and depends on the external CUA Driver.
- The README discloses CUA Driver telemetry as part of the beta integration. That conflicts with HLNA's no-telemetry requirement unless removed/replaced.
- HLNA should not adopt the CUA Driver as its permanent OS adapter. Use Windows UI Automation + Windows.Graphics.Capture and Linux XDG Desktop Portal/PipeWire/EIS adapters. Preserve the visible active state, selected-window scope, immediate stop and explicit session consent.

## 8. Adaptive learning and memory

The learning system is a particularly strong fit for HLNA's original goal. A deeper pass through corrections, diagnosis, held-out evaluation and the quiet-hours runner found a more sophisticated lifecycle than a generic memory-summary loop.

- Learning is a separate module with a pause/enable setting and ask-first application mode.
- Capture hooks observe model calls, tool calls, approval events, retries and channel senders. They enqueue lightweight records; a background writer handles serialization, redaction and persistence away from the active agent turn.
- The writer starts when work arrives, exits when idle and does not hold a database connection open between batches.
- Learning uses a separate SQLite database in WAL mode, per-operation connections, secure_delete, content-addressed blobs and conversation ownership/provenance.
- Excluding/deleting a conversation purges owned records/blobs and marks derived lessons/releases for review.
- Held-out decisions are kept out of training/drafting evidence.
- The learning subsystem is lazily imported only when enabled. Experimental practice, quick questions and strategy trials have a separate switch.
- Current defaults enable learning and provide a monthly model-call budget. HLNA should ask during onboarding or make learning opt-in, with clear pause, inspect, export and delete controls.
- Correction detection is deterministic and deliberately conservative: it recognizes clear correction openings, excludes ambiguous or withdrawn corrections, waits for the conversation to settle, and does not call a model for this detection step.
- Every second confirmed correction with an accepted redo/reference is held out from drafting/training, in chronological order. Held-out decisions and their corrected actions become hidden evaluation cases; imported partial-history evidence is not used as exact training or held-out evidence.
- Nightly diagnosis groups corrections, stops, retries, approval denials and repeated failures by work type. It leaves held-out examples out, deduplicates prior rejected/used proposals, and uses one default-model call per issue at the lowest effort to draft a lesson, behaviour, skill create/patch, training proposal, or wait for more examples.
- Drafts are not used immediately. They go through a separate evaluation worker that runs the real agent runtime against a throwaway data folder and fake app/tool fixtures. On Windows the worker uses a private kill-on-close Job Object; elsewhere it uses its own process group. Credentials are passed through stdin into an in-memory keyring rather than written to the worker's disk/logs.
- The quiet-hours runner checks once per minute, performs diagnosis/testing only when the user is inactive, and stops before the next model call when the person returns or learning is paused. Personal-model training requires the separate Train during quiet hours setting, installed training engine/weights, an available dataset and idle conditions.
- The monthly learning model-call budget defaults to two million tokens; zero disables learning model calls. Local model calls are not counted against this hosted-token budget. This is a useful control, but HLNA should add a separate local compute/time budget so local reflection cannot monopolize a small GPU.
- Personal-model training is separate and optional. The former 2B training tier has been retired; Qwen3.5 9B is now the smallest local personal-model tier, and Row-Bot requires at least 16 GB VRAM for local training. On the known 4 GB VRAM laptop, local fine-tuning is not available; the app should retain lessons, memory and reusable skills without training weights. Hosted training exists but is not part of HLNA's no-cost/local-first default.
- The broader memory system includes SQLite, vector retrieval/FAISS, knowledge graph and periodic extraction/refinement. Background memory extraction starts after five minutes idle, then repeats every two hours while the app remains idle. It uses the default chat model to extract facts from only changed conversation messages, tracks per-thread watermarks, excludes the active conversation and stops when the user returns. It also exposes the currently running local model to the learning resource lease so extraction and personal-model training do not compete for the same GPU. This should be disabled or made manual in the Low Power profile.
- Embedding configuration defaults to local mxbai-large-v1 (documented download size about 675 MB) and auto_unload=false. The local embedding provider explicitly loads on CPU, not GPU, and caches the provider after first use. A Nomic v1.5 option is documented as lower memory pressure; Qwen3 0.6B is another local option. HLNA should start with FTS-only or a smaller embedding model, set auto_unload=true in Low Power, and load embeddings only when semantic retrieval is requested.
- Dream Cycle is enabled by default, checks every 30 minutes, and normally runs in a quiet 1–5 AM window. It uses the default chat model to merge/enrich/infer memory relationships, but defers while the app is busy, any generation is active, or personal-model training holds the resource lease. HLNA should disable it by default in Low Power and let the user enable a scheduled or manual reflection window.

**Best reusable ideas:** structured event capture, a separate learning store, provenance and deletion ownership, held-out evaluation, memory review, reversible skill releases, and a quiet background writer that exits when idle. Keep routine preference/pattern learning deterministic; reserve LLM calls for occasional reflection and skill proposals.

### Adaptive learning: what is cheap and what costs inference

Row-Bot's learning system is more than a nightly memory summary. It separates four workloads:

1. **Capture (cheap, per turn):** model/tool/approval seams enqueue small references. A single daemon writer serializes, redacts and persists records off the active turn. It starts on the first item, exits when idle, and does not keep a database handle between batches. Confirmed corrections are classified with conservative fixed rules rather than a model call.
2. **Diagnosis (model calls, scheduled):** during quiet hours, the runner groups user corrections, retries, denied/stopped actions and failed steps. It makes at most six issue-diagnosis calls per night at the lowest effort, then drafts a lesson, workflow behaviour or skill proposal. Drafts are not activated immediately.
3. **Evaluation (bounded model/tool work):** proposed changes are tested against held-out user corrections and task packs in throwaway workspaces, with executable verifiers preferred over judge models. Equal budgets and fixed metrics compare a change against no change. A passing proposal is presented for user review/approval; learning cannot change permissions, tools, goals, limits or hidden tests.
4. **Experimental learning and personal-model training (optional, expensive):** method-vs-method trials require a substantial new-problem threshold and reserve part of the monthly token budget. Personal-model fine-tuning requires a separate engine, weights, datasets and GPU room; it is not the mechanism needed for ordinary adaptive behaviour.

**Important distinction:** HLNA can preserve the useful adaptive-learning loop without continuously running a second agent or training model weights. Keep capture and correction detection on; defer diagnosis, drafting and evaluation until user-configured quiet hours; cap model calls and stop immediately when the user returns. Leave experimental method comparison and personal-model fine-tuning off by default. This preserves learning from use while keeping the active chat model as the only normal inference workload.

Memory extraction and Dream Cycle are separate from learning capture. Extraction turns eligible conversation messages into structured memories; Dream Cycle periodically reconciles similar memories and inferred relationships. Neither is required to capture corrections for the learning system. HLNA should keep these schedules independently configurable and avoid launching either in Low Power unless explicitly enabled.

### Startup work and resident background services

A source-level pass through app.py shows a broad startup sequence, even before the user requests a feature:

- Stability hooks and the local performance monitor start at launch. The monitor ticks every 2 seconds for event-loop lag, logs RSS/VMS/thread count every 60 seconds, and walks Python object counts hourly.
- The shared tools/knowledge-graph/MCP import set is warmed before background workers start.
- Memory extraction and Dream Cycle schedulers are started on every normal launch; actual LLM work is idle/quiet-window gated. The learning runner starts when learning is enabled (upstream default is enabled).
- Workflow scheduler, updater scheduler, integration catalog scheduler, plugin runtime refresh and enabled-MCP discovery are started.
- All channel adapter modules (Telegram, Slack, SMS, Discord and WhatsApp) are imported at startup so they self-register, even though live channel auto-start only happens for explicitly configured channels.
- An apps prewarm task is scheduled in the background. Configured channels and tunnels may auto-start only if previously enabled.

Most of this is useful product infrastructure, but the resident-service count is larger than a minimalist chat client. For HLNA Low Power, retain crash recovery and essential state repair, but:
- Import only enabled channel adapters; load plugins and MCP servers on first use or when explicitly enabled.
- Skip app prewarm unless an integration is opened.
- Keep the event-loop monitor but lower its cadence; make object-count walks manual/diagnostic-only.
- Do not start Dream Cycle, automatic memory extraction or learning reflection until the user enables a quiet-hours schedule. Keep cheap structured learning capture separate.
- Start the task scheduler only when at least one schedule exists; use event-driven OS wakeups where possible.
- Keep updater/catalog refresh and account connection checks manual or explicitly enabled.

## 9. Resource profile and optimization evidence

Positive signals:
- Optional extras separate voice, browser, media, embeddings and training dependencies.
- Lazy imports keep optional subsystems out of startup paths.
- Local embedding sessions and model resources are loaded on demand and released after use where possible.
- Background memory extraction is idle-aware and stops when the user returns.
- Agent orchestration has bounded child-agent concurrency and iteration limits.
- Computer use is session-scoped rather than a permanent screen-capture service.
- The project includes performance probes for RSS/VMS, thread counts, event-loop lag, provider/model settings, token counters and UI rendering.

Unknowns:
- No trustworthy published idle/active RAM or CPU benchmark was found in the inspected documentation.
- No measured 4 GB VRAM local-model benchmark was found.
- No evidence yet that the full installed product keeps all optional modules unloaded at runtime.
- The package size is large, but it is not a runtime measurement.

Required benchmark before selection:
1. Fresh Windows 11 install, no developer tools and no Docker.
2. First launch with no model configured.
3. Idle desktop for 30 minutes with channels, browser, voice, computer use, background memory and scheduled tasks disabled.
4. Chat with the user's 2B quantized Ollama model.
5. One browser task, one MCP task, one offline voice task, one computer-use session and one learning reflection, each measured separately.
6. A low-power profile with one model request at a time, one agent, FTS-only memory and no automatic reflection.
7. Record app RSS, total system RAM, CPU, VRAM, startup time, model load time, background wakeups and package size separately.

## 10. HLNA adaptation plan if Row-Bot is selected

- Keep the existing UI and core agent loop if performance is acceptable.
- Make Ask the default for every new conversation; Auto and Hands-off are explicit choices.
- Disable install-count telemetry and all CUA telemetry. Replace CUA Driver with native OS adapters.
- Disable host shell by default. Route model-generated code through a fail-closed sandbox; do not silently fall back to host.
- Retain the Developer shadow-workspace/diff-import UX but replace or harden its Docker sandbox with Windows AppContainer and Linux-native isolation, with explicit CPU/RAM/PID caps.
- Keep adaptive learning's cheap structured capture and deterministic correction detection enabled by default, with clear privacy controls. Run diagnosis, proposal drafting and evaluation only on demand or in configured quiet windows.
- Disable Qwen3.5 9B personal-model training by default. Do not make model fine-tuning necessary for adaptive learning.
- Use one shared Ollama/llama.cpp provider service. Avoid duplicate local model servers and parallel agent swarms on low-power devices.
- Package the local inference runtime and download a suitable small model only after user selection; do not require a separately installed Ollama runtime on a fresh machine.
- Expose Low Power, Balanced and Full capability profiles. These profiles change concurrency and background activity, not the set of features the user can access.

## 11. Decision

Row-Bot is now a **whole-assistant finalist** because it combines broad feature coverage, an advanced approval UX, MCP fail-closed defaults for unknown effects, adaptive learning, local voice options, active maintenance and a permissive Apache-2.0 license.

It is **not selected yet**. The decisive unknown is runtime performance on modest hardware. The largest engineering gaps are host-shell isolation, fresh-install model runtime packaging, telemetry removal and replacing the CUA Driver. If its idle/active resource profile is acceptable after disabling optional background work, it may be the best reuse-first foundation; if not, its learning, approval and UX systems remain valuable references.

## Sources

- Repository and README: https://github.com/siddsachar/row-bot
- Latest release: https://github.com/siddsachar/row-bot/releases/tag/v5.4.0
- Architecture: https://github.com/siddsachar/row-bot/blob/main/docs/ARCHITECTURE.md
- Approval policy: https://github.com/siddsachar/row-bot/blob/main/src/row_bot/approval_policy.py
- Approval gate: https://github.com/siddsachar/row-bot/blob/main/src/row_bot/tools/approval_gate.py
- Agent tool gate: https://github.com/siddsachar/row-bot/blob/main/src/row_bot/agent.py
- MCP runtime: https://github.com/siddsachar/row-bot/blob/main/src/row_bot/mcp_client/runtime.py
- Shell tool: https://github.com/siddsachar/row-bot/blob/main/src/row_bot/tools/shell_tool.py
- Developer sandbox runtime: https://github.com/siddsachar/row-bot/blob/main/src/row_bot/developer/sandbox_runtime.py
- Computer-use policy: https://github.com/siddsachar/row-bot/blob/main/src/row_bot/computer_use/policy.py
- Computer-use service: https://github.com/siddsachar/row-bot/blob/main/src/row_bot/computer_use/service.py
- Learning correction detection: https://github.com/siddsachar/row-bot/blob/main/src/row_bot/learning/corrections.py
- Held-out evaluation: https://github.com/siddsachar/row-bot/blob/main/src/row_bot/learning/holdout.py
- Nightly diagnosis: https://github.com/siddsachar/row-bot/blob/main/src/row_bot/learning/diagnosis.py
- Learning evaluation worker: https://github.com/siddsachar/row-bot/blob/main/src/row_bot/learning/eval_worker.py
- Quiet-hours runner: https://github.com/siddsachar/row-bot/blob/main/src/row_bot/learning/runner.py
- Learning spend budget: https://github.com/siddsachar/row-bot/blob/main/src/row_bot/learning/spending.py
- Learning capture: https://github.com/siddsachar/row-bot/blob/main/src/row_bot/learning/capture.py
- Learning store: https://github.com/siddsachar/row-bot/blob/main/src/row_bot/learning/store.py
- Learning settings: https://github.com/siddsachar/row-bot/blob/main/src/row_bot/learning/__init__.py


## Final 5.4.0 update — 30 November 2026

The final foundation recommendation is now recorded in [FINAL_FOUNDATION_AND_IMPLEMENTATION_BLUEPRINT.md](FINAL_FOUNDATION_AND_IMPLEMENTATION_BLUEPRINT.md). Row-Bot v5.4.0 is the preferred candidate, not yet selected. The exact release commit is 29f38e47f76e41ba86e866b5d91454f4fd4899c1. The annotated tag object is unsigned, while the target commit is verified as signed. The published Windows and Linux assets have release SHA-256 digests; verify them before any reuse or redistribution.

### 5.4 Learning defaults

The 5.4 release changes the adaptive-learning baseline materially:
- Learning is enabled by default and captures corrections, stopped replies, retries, declined actions and failed steps from the user's own eligible chats/workflows/goals.
- It excludes other people's chats, incognito chats, autonomous work and secrets; users can exclude individual chats.
- Quiet-hours diagnosis and tests use the selected default model, with a default 2M-token monthly budget for hosted model calls. The local-model path does not count against provider token costs, but still consumes local compute.
- Ask First is the default for adopting lessons/workflow/skill changes.
- Experimental practice/strategy trials and personal-model training are separately opt-in.
- Personal-model training targets a much larger GPU tier than the known 4 GB laptop GPU.

HLNA should set Low Power Learning's model-call budget to zero while retaining inexpensive capture; Balanced and Full may offer explicit user-configurable quiet-hours budgets. This is a profile policy, not a removal of Learning features.

### 5.4 privacy and Windows package corrections

- Install statistics are a separate daily telemetry feature, on by default. The app setting/environment switch can turn it off, but HLNA should remove the feature and set ROW_BOT_INSTALL_COUNT=0 as defense in depth.
- The CUA Driver sends content-free product events to PostHog after a consent notice. Row-Bot cannot disable or rebrand that upstream telemetry. HLNA must not ship the CUA integration.
- The 433.8 MB Windows installer bundles Python and runtime dependencies; Node is build-time only and the package does not download Python packages during installation.
- The launcher uses pywebview. Its Chromium renderer requires WebView2 Runtime. Windows 11 includes it, and most Windows 10 systems have it, but Microsoft documents devices where it is absent. The current installer script does not guarantee this dependency is provisioned. Add a WebView2 detection/bootstrapper or verified browser fallback and test clean Windows 10/11.
- The 819.1 MB Linux x86_64 tarball is a self-contained Python app package but defaults to browser mode; native window/tray and Playwright system dependencies remain platform-specific. CachyOS KDE Wayland is not proven by Ubuntu/Debian/Fedora CI coverage.

These findings strengthen Row-Bot's candidacy while defining non-negotiable HLNA patches. No application code has been copied.
