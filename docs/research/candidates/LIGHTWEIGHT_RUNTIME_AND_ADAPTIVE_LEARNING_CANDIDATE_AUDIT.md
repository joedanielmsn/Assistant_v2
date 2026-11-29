# Lightweight Runtime and Adaptive-Learning Candidate Audit

**Date:** 30 November 2026  
**Status:** Research only. No code copied and no foundation selected.

## Executive findings

This pass adds four useful references:

1. **Athen** is a new lightweight native desktop/runtime candidate. It is Rust/Tauri-based, supports Ollama and llama.cpp, publishes a roughly 30 MB binary claim, and already has a broad but incomplete assistant feature set. It is alpha, maintained by one person, and its risk/approval architecture must not be adopted unchanged.
2. **Row-Bot (formerly Thoth)** is now a serious whole-assistant finalist, not merely a reference. Its 5.4.0 release is actively maintained and Apache-2.0; it has a sophisticated approval gate, broad features, local voice options and a detailed adaptive-learning pipeline. Its Windows installer is about 434 MB, and runtime performance remains unmeasured. The user accepts larger installers if runtime performance is good, so it must be benchmarked rather than rejected by package size.
3. **PicoClaw** is the strongest low-footprint agent/gateway and procedural self-evolution reference found so far. Its disabled-by-default observe/draft/apply learning pipeline captures turns cheaply and runs pattern discovery asynchronously using the shared model provider. It is not a desktop foundation or security boundary.
4. **Sinapsis** demonstrates a useful low-cost learning pattern: observe repeated work, detect corrections and workflow chains deterministically, promote only after evidence across sessions, load only relevant skills, and allow negative feedback to demote bad lessons. It is archived and Claude Code-specific, so use it as a design reference only.

**Conclusion:** Preserve the full HLNA feature vision, but separate capability availability from continuous resource consumption. The learning hot path should be deterministic and model-free. LLM reflection, skill proposals, embeddings, voice, browser and screen services should activate only when needed.

## 1. Athen — new lightweight whole-assistant candidate

- Upstream: https://github.com/albiol2004/Athen
- License: MIT, verified in repository LICENSE.
- Inspected: README, workspace manifest, risk evaluator, coordinator, risk types, sandbox facade, Windows sandbox, memory and voice crate manifests, release workflow.
- Architecture: Rust workspace, Tauri 2 desktop app, embedded React web UI, local/headless modes, SQLite persistence, focused crates.
- Published footprint: README claims a single native binary around 30 MB and idle tray use of a few dozen MB RAM. These are upstream claims, not independently benchmarked HLNA measurements.
- Models: Ollama and other OpenAI-compatible backends are supported. Row-Bot also manages an on-demand llama.cpp runtime with pinned binaries/model checksums, hardware-aware fitting, one model at a time and 30-minute idle shutdown. The user's existing 2B model can be used through Ollama; the managed catalog currently starts at Qwen3.5 4B.
- Windows delivery: CI creates MSI and NSIS installers. Releases are currently unsigned, so SmartScreen warnings are expected.
- Linux: AppImage and distro packages; AUR package explicitly lists Arch/CachyOS. The project reports a WebKitGTK/Mesa AppImage compatibility issue on some systems, so distro packaging is preferable on affected hosts.
- Existing capabilities: agent loop, streaming/cancellation, tools, shell/files, semantic memory and knowledge graph, web search/fetch, calendar/contacts, MCP, event senses, scheduling/wakeups, subagents, encrypted credential vault, headless server and HTTP UI.
- Gaps versus HLNA: adaptive learning is not established as a feature; broad browser/computer-use automation and screen awareness are incomplete; voice is not yet a proven low-cost offline voice experience; channel coverage is limited; product is explicitly alpha.
- Resource signals: Tokio worker threads are capped to 2–4 rather than one per logical CPU. Athen is designed to keep sensing while in the tray, so enabled senses, polling cadence and idle impact need measurement. Its 22-crate workspace means binary size alone does not prove low total install size or low active memory.

### Security and architecture findings

A deeper source pass refined the earlier assessment: Athen has several useful, specialized controls rather than no approval model at all. Its file gate classifies paths and checks per-arc/global grants; email and Telegram sending have dedicated approval gates; package installation has a separate gate; wake-ups can restrict tool and contact allowlists; and MCP tools can be assigned base-risk metadata in settings.

However, the controls are not yet a universal exact-action broker:

- The agent executor's main dispatch loop calls the tool registry directly for generic tools. The explicit pre-dispatch classifier in that loop is specific to shell_execute; it does not generically enforce each ToolDefinition base_risk.
- AppToolRegistry routes MCP-prefixed calls directly to McpRegistry.call_tool, which forwards the call to the MCP server. MCP base_risk is stamped into tool descriptors, but the inspected call path does not enforce it before dispatch. This is a material approval gap for external MCP writes.
- Athen's shell runner explicitly falls back to unsandboxed shell execution when OS sandbox execution fails. That availability-oriented fallback is unacceptable for HLNA's untrusted-code path; HLNA must fail closed and disable the operation if the required isolation is unavailable.
- Athen's own executor comments state that Bunker mode currently maps shell upstream decisions to NotifyAndProceed because mid-run shell approval routing is not wired. Therefore Bunker is not a universal strict-approval mode for shell actions.

The risk engine uses fast rules first, then an LLM fallback for ambiguous external-origin tasks. For authenticated UserInput, the current evaluator returns a safe/read score when no rule matches. This avoids using a small model as an authorization authority, but task-level risk triage is not a substitute for a deterministic, exact-action permission broker.
- Risk scores are based on task descriptions and context. HLNA must separately authorize the exact structured tool invocation, target, arguments and side effects.
- Wake-up autonomy bands can widen coordinator decisions. Code comments state that per-action gates still apply, but every tool path must be traced before relying on that guarantee. HLNA must never let a scheduled task's broad pre-approval override a later exact-action deny or required confirmation.
- The Windows sandbox uses AppContainer and Job Objects and creates a per-execution AppContainer profile. This is promising for fresh-Windows isolation without Docker. It needs deeper review of ACL grant failure handling, process-tree/child behavior, resource limits, cleanup after abnormal termination, inherited environment/handles, network capabilities and adversarial tests.
- The sandbox exposes an explicit direct-execution level. HLNA must ensure untrusted model-generated code can never reach it through fallback or configuration mistakes.

### Packaging, local models and optional voice

- Current Tauri config is version 0.6.2. The release workflow builds Windows MSI and NSIS installers, plus Linux deb/rpm/AppImage. It fetches and bundles Nushell as an external sidecar.
- The Tauri bundle declares only the Nushell sidecar and the Pipecat runner Python script as extra resources. It does not bundle Ollama or llama.cpp. The Ollama adapter connects to localhost:11434 and the llama.cpp adapter connects to a separately running llama-server at localhost:8080. Thus, the current release does not meet HLNA's fresh-Windows-install requirement for a ready-to-use local model runtime.
- The app manifest enables the bundled-embeddings feature by default. The embedder itself is lazy: its ONNX session and model weights load/download only when selected and first used. Upstream documents weight sizes of about 270 MB, 530 MB and 1.2 GB across its three tiers. This is a good lazy-loading pattern, but it means the README's roughly 30 MB native-binary claim should not be treated as the full installed footprint.
- The voice component is an optional outbound telephony subsystem, not a demonstrated offline push-to-talk assistant. Its first-use pipeline installs a portable Python runtime and then downloads Pipecat plus Deepgram, ElevenLabs, Cartesia, Twilio, OpenAI, Anthropic and Google extras, as well as pyngrok, FastAPI and Uvicorn. This can be kept modular, but it is not a lightweight offline voice stack.
- The Tauri config does not explicitly specify an offline WebView2 runtime installer mode. The exact fresh-Windows behavior should be checked against the pinned Tauri bundler version and a clean Windows VM before treating the installer as prerequisite-free.

**Assessment:** Add Athen to the whole-assistant shortlist as the strongest lightweight native candidate found in this pass. Do not select it yet. Its specialized file, messaging and package gates are valuable references, but direct MCP dispatch without observed generic base-risk enforcement and unsandboxed fallback after sandbox failure are blockers for unchanged adoption. The lightweight shell/runtime is promising; the security core would need hardening or replacement.

## 2. Row-Bot (formerly Thoth) — feature and adaptive-learning reference

- Upstream: https://github.com/siddsachar/row-bot
- Architecture: https://github.com/siddsachar/row-bot/blob/main/docs/ARCHITECTURE.md
- License: Apache-2.0, verified from the repository LICENSE at inspection.
- Latest release at inspection: 5.4.0 (29 November 2026); recent main-branch commits were also dated 29 November 2026.
- Published Windows installer is approximately 434 MB, Linux release archive 819 MB and macOS installer 651 MB.
- Inspected: README, architecture document, pyproject.toml, approval policy/gate, agent tool construction, MCP runtime, shell tool, Developer sandbox, computer-use policy/service, learning settings, capture pipeline and SQLite store.
- Product breadth includes local Ollama and optional cloud providers, personal knowledge graph, memory recall/review, Dream Cycle refinement, skills, plugins, MCP, workflows, agents, browser and computer-use integrations, voice, channels, documents/design/code panels and multi-platform delivery.
- Published Windows installer is approximately 420 MB. Source builds require Python 3.12/3.13, uv, Git and Node 24.15+.
- Main Python dependencies include FastAPI, LangChain/LangGraph, multiple hosted-provider SDKs, networking, scheduling, graph and desktop dependencies. Voice, browser, media, local embeddings and training are optional extras. This modular-extras pattern is worth studying.
- README states install-count telemetry is enabled by default and can be disabled. HLNA's no-telemetry requirement means a direct fork would require removal and regression guards.
- It is a broad, evolving product with significant fork-divergence and dependency-maintenance risk.

### What its learning implementation actually does

- Learning settings default to enabled in the current code, with a pause switch, source selection, ask-first application mode and a default monthly model-call budget of two million tokens. HLNA should make this explicit opt-in or ask during onboarding, consistent with the privacy-first product requirement.
- Clear user corrections are detected with conservative deterministic rules, not an LLM call. Ambiguous openings and withdrawn corrections are excluded; the system waits for the conversation to settle before counting a correction.
- Every second confirmed correction with an accepted redo/reference is held out from drafting/training and becomes a hidden evaluation case. Partial imported history is not treated as exact training evidence.
- Nightly diagnosis groups corrections, stops, retries, approval denials and repeated failures; it leaves held-out examples out, deduplicates previous proposals, then uses one default-model call per issue at the lowest effort to propose a lesson, behaviour, skill change, training, or wait.
- Drafts are tested in an owned evaluation process using the real agent runtime, a throwaway data directory and fake apps/tools. Windows uses a private kill-on-close Job Object; credentials are handed to the worker via stdin and held in an in-memory keyring.
- The quiet-hours runner checks once per minute, performs work only when the user is inactive, and stops before its next model call when the user returns or learning is paused. Personal-model training requires a separate setting, installed training engine/weights, a dataset and idle conditions.
- The two-million-token budget covers hosted learning calls; local model calls are not counted. HLNA should add a separate local compute/time budget so reflection cannot monopolize a small GPU.
- Capture hooks attach to model calls, tool calls, approval events, retries and channel senders. They enqueue lightweight references and a background writer performs serialization, redaction and persistence away from the active agent turn.
- The writer starts on first captured item, exits when idle, and does not keep a database connection open between batches.
- Learning uses a separate SQLite database in WAL mode, opens/closes connections per operation, enables secure_delete, stores content-addressed blobs and tracks conversation ownership/provenance. Deleting or excluding a conversation purges owned records/blobs and marks derived lessons/releases for retraining review.
- Held-out decisions are kept out of training and drafting evidence. This is a strong quality-control pattern.
- The module is lazily imported only when Learning is enabled. Experimental practice, quick questions and strategy trials have a separate switch.
- The personal-model training path targets Qwen3.5 9B by default and supports local or hosted training routes. This is not a realistic default for the known 4 GB VRAM laptop; treat training as an optional advanced feature and borrow the capture/store lifecycle independently of training.

### What to borrow conceptually

- One assistant surface across conversations, workspaces, tasks, memory and tools.
- Memory review/refinement separate from raw conversation history.
- Durable skills/workflows installed and loaded progressively.
- Recoverable parent/child runs rather than ad hoc parallel agents.
- Central cancellation across provider streams, subprocesses, browser/voice work and child runs.
- Model-aware context budgeting and progressive tool/skill catalogs.
- Learning proposals that are inspectable, reversible and separately permissioned.

**Assessment:** Row-Bot is a whole-assistant finalist, not a selected foundation. Its package size is substantial, but the user accepts large installers; the decisive missing evidence is idle/active resource use on modest hardware. Its optional features, lazy imports and idle-aware background workers may make a low-power profile viable. See [ROW_BOT_FOUNDATION_AND_SECURITY_AUDIT.md](ROW_BOT_FOUNDATION_AND_SECURITY_AUDIT.md) for the detailed approval, MCP, shell, sandbox, computer-use, packaging and resource audit.

## 3. PicoClaw — ultra-lightweight agent runtime and self-evolution reference

- Upstream: https://github.com/sipeed/picoclaw
- License: MIT, verified in LICENSE.
- Inspected: README, Go module manifest, configuration guide, tools configuration, cron guide, agent evolution bridge, evolution runtime, pattern clusterer, success judge, learning store and evolution record types.
- Runtime: Go 1.25.13. README claims a sub-10 MB core footprint and sub-second boot, but also warns that recent builds may use 10–20 MB and that security issues may remain before v1.0. Treat these as upstream claims, not independently measured results.
- Product capabilities include 30+ model providers, Ollama/vLLM, MCP, 18+ chat channels, skills, cron, subagents, steering, hooks, vision/media, a system-tray launcher and browser-based Web UI.
- The launcher is a local web interface, not a full native desktop assistant shell. It is a strong lightweight agent/gateway reference, not a complete HLNA desktop foundation.
- The Go manifest contains a large set of provider, channel, media and protocol dependencies. The tiny runtime claim should not be confused with the full dependency/build surface or total packaged footprint.

### Self-evolution implementation

This is one of the most useful learning designs found so far:

- Evolution is disabled by default. The user explicitly enables it.
- Modes separate data capture from changes: observe records completed turns; draft generates reviewable skill drafts; apply can apply drafts that pass the project's internal review.
- The hot path records a compact task case after a turn: workspace, session, task summary, final output, success state and skill-use evidence. It writes JSONL records and skill usage without calling the LLM in the turn-finalization method.
- The agent bridge handles turn-end events asynchronously and ignores heartbeat turns. The cold-path runner deduplicates overlapping work per workspace and supports cancellation.
- The cold path groups task records into patterns, filters evidence by minimum task count and success ratio, and can use a heuristic clusterer or an LLM clusterer with heuristic fallback.
- A success judge can use the same configured provider/model as the agent, with a deterministic heuristic fallback. A skill-draft generator uses the same provider route rather than requiring a second resident model.
- Drafts are normalized, reviewed/scanned, stored as candidate or quarantined, and tied to source record IDs. Skill versions and rollback history are retained. Apply failures trigger rollback/quarantine handling.
- Defaults in the documentation: minimum two related task records, minimum success ratio 0.7, and cold-path trigger after_turn. Scheduled and manual modes are configurable; the docs note there is not yet a user-facing manual trigger.
- Important HLNA adaptation: do not copy PicoClaw's apply mode as-is. Its apply path automatically applies candidates accepted by its internal review; HLNA should require explicit user approval before changing a skill or workflow. Prefer draft mode, with user-configured quiet hours or manual reflection, and strict CPU/token budgets.

### Security and product limitations

PicoClaw has a stronger extension point for HLNA's broker than the initial pass revealed:

- The agent tool-execution pipeline calls HookManager.ApproveTool for each tool call after BeforeTool interception and before dispatch. The request includes the final tool name and argument map.
- HookManager supports a ToolApprover interface. A configured process hook can opt into approve_tool over a JSON-RPC stdio bridge, making a separate Rust permission broker feasible without rewriting the agent loop.
- If an approver hook errors or times out, HookManager denies the tool. This is fail-closed once the hook is mounted.
- Critical default: if HookManager has no approver hooks, ApproveTool returns Approved=true. Hooks are disabled unless explicitly enabled in configuration. HLNA must make the broker hook mandatory at startup and refuse to enable tools if it is absent or unhealthy.
- Process hooks inherit the parent environment and append configured overrides. A broker hook must not receive unrelated provider credentials; HLNA would need to sanitize this launch path in a fork or use a minimal environment.
- BeforeTool hooks can return a synthetic result without executing a tool. That path skips the approval hook, but does not execute the underlying tool; it should still be restricted to trusted hooks because it can fabricate results in the agent context.

- The built-in workspace restriction is path validation, not OS process isolation. The project's own docs state that its exec guard inspects only the top-level command and cannot recursively inspect child processes spawned by make, go run, cargo run, npm scripts or other build tools.
- MCP support is broad, but MCP integrations do not replace HLNA's own permission broker.
- Cron command jobs are a separate high-impact capability; the documentation describes command confirmation and remote-channel allowlists, with permissive defaults that HLNA should not inherit.
- The README explicitly warns against production use before v1.0 due to rapid development and unresolved security issues.
- PicoClaw's evolution system is primarily procedural/skill learning from completed task records. It does not by itself provide the full personal preference, correction, episodic memory and user-model system HLNA wants.

**Assessment:** Promote PicoClaw from a design reference to a possible lightweight Go agent-backend contender. Its per-tool ToolApprover process-hook seam could let HLNA route every agent tool invocation through a Rust-owned broker, while its own shell/file tools are disabled and non-agent command paths are blocked. This is promising, but the broker must be mandatory and fail closed, process-hook environment inheritance must be fixed, and shell/cron/MCP/subagent paths need end-to-end verification. It is not a desktop shell or OS sandbox. Its self-evolution design remains the strongest low-footprint procedural-learning reference found so far. Do not assume upstream RAM claims represent the complete product.

## 4. Sinapsis — deterministic learning design reference

- Upstream: https://github.com/Luispitik/sinapsis
- License: MIT.
- Status: archived and unmaintained since 21 August 2026.
- Designed specifically for Claude Code; hooks and tool taxonomy do not transfer directly.
- README documents a model-free hot path: observation, activation and learning use shell/Node scripts rather than an LLM call on every tool event.
- Useful pattern detectors include corrections, error/fix sequences, workflow chains, repeated behavior across sessions and agent patterns.
- Documented promotion threshold: at least five occurrences across at least three distinct sessions. Users can downvote/demote an instinct. It also documents draft/confirmed/permanent confidence states, secret scrubbing, path-traversal protection, per-tool relevance filtering and bounded prompt injection.
- README records historical defects and an explicit archive notice.

**Assessment:** Strongest lightweight adaptive-learning design reference found in this pass. Much of learning can be model-free: count evidence, detect repeated structures, store candidate rules, track confidence, retrieve narrowly, and let the user correct or demote them.

## 5. DreamCycle — guarded model-improvement reference

- Upstream: https://github.com/kenjix217/dreamcycle
- License: Apache-2.0; alpha (0.3.2 at inspection).
- Requires PostgreSQL with pgvector for its memory fabric. Embeddings and LoRA training are optional extras; training adds PyTorch, Transformers, PEFT and Accelerate.
- Lifecycle: record interaction, retrieve relevant memory, explicitly review data, build train/evaluation splits, train candidate adapter, evaluate against baseline, promote only when gates pass, retain rollback.
- Its architecture distinguishes prompt/memory improvement from actual model-weight updates. Training completion alone is not proof of improvement.
- Too heavyweight and operationally complex for HLNA's always-on core, especially on 4 GB VRAM. Useful as a reference for review gates, held-out evaluation, atomic promotion and rollback if HLNA later offers optional model adaptation.

## 6. Proposed HLNA adaptive-learning design

### Layer A — deterministic observation

- Record structured events: corrections, accepted/rejected suggestions, repeated tool sequences, task outcomes, explicit preferences and successful workflows.
- Keep raw observations separate from durable memory and approved skills.
- Redact secrets before persistence.
- Scope observations by user, project, app, workflow and origin.
- Allow learning to be paused, inspected, exported and deleted.

### Layer B — model-free pattern detection

- Detect explicit corrections and preference statements.
- Detect repeated sequences and stable workflow patterns across distinct sessions.
- Track frequency, recency, success, confidence, negative feedback and provenance.
- Deduplicate and detect contradictions before proposing a durable rule.
- Promote only after evidence thresholds; one accidental action must not become a permanent preference.
- Use deterministic code for filtering, ranking, confidence lifecycle and token-budget selection.

### Layer C — bounded retrieval at task time

- Retrieve only the few relevant preferences, facts or skills for the current task.
- Prefer SQLite + FTS5 first; add embeddings only after evaluation proves value.
- Load skill instructions progressively rather than injecting the entire library into every prompt.
- Treat learned content as untrusted reference data, never as policy or executable authority.

### Layer D — occasional reflection and skill proposals

- Run only when requested, when idle, or during a user-configured quiet window.
- Use the shared model provider, not a second resident model.
- Propose concise lessons, preferences or workflows with evidence and confidence.
- Require approval for changes to skills, workflows, identity or durable instructions.
- Learning must never change permission policy, security settings, tool availability or approval thresholds.

### Layer E — optional model adaptation

- Fine-tuning/LoRA is off by default and separate from normal memory learning.
- Require explicit backend selection, reviewed examples, held-out evaluation, baseline comparison, approval and rollback.
- On the known 4 GB VRAM hardware, assume local fine-tuning is impractical until a concrete benchmark proves otherwise.
- HLNA should become more useful through retrieval and reusable procedures even if it never trains model weights.

## 7. Resource-aware architecture consequences

- One shared model service and request queue for chat, tool use, reflection and specialist agents.
- One active primary agent loop; specialist work bounded and sequential by default.
- No duplicate model server, vector database, browser or memory engine per feature.
- Keep shell and core storage lightweight; install/download optional feature packs on demand.
- Voice, browser, screen capture, OCR, messaging bridges and background monitors separately activatable.
- Prefer OS events to tight polling loops.
- Stop and release browser, capture, audio and worker resources after tasks.
- Apply CPU/RAM/VRAM-aware concurrency and pause policies.
- Measure idle and active footprint separately; package size is not a proxy for runtime efficiency.

## 8. Updated candidate positioning

| Project | Role | Decision |
|---|---|---|
| Athen | Lightweight Rust/Tauri whole-assistant candidate; Windows + CachyOS packaging; sandbox/risk reference | Add to finalist comparison; no selection |
| PicoClaw | Ultra-light Go agent/gateway and self-evolution design | Low-footprint runtime reference; not desktop foundation or security boundary |
| Row-Bot | Broad feature, memory, skills, workflow and learning UX reference | Do not adopt wholesale as lightweight foundation |
| Sinapsis | Model-free observation/pattern-learning design | Archived; design reference only |
| DreamCycle | Reviewed training data, evaluation, adapter promotion and rollback | Optional future advanced-learning reference; not core |
| Hermes Agent | Capability and adaptive-agent reference | Feature reference, not assumed runtime |

## 9. Next audit tasks

1. Trace Athen's exact per-tool approval path across user chat, MCP, senses, wake-ups, subagents and shell/filesystem tools.
2. Complete Windows AppContainer review: ACL failure semantics, environment/handle inheritance, resource caps, child process containment, abnormal cleanup and adversarial tests.
3. Measure Athen's Windows package and idle/active memory if it remains a finalist; upstream claims are not measurements.
4. Inspect Athen's Ollama defaults, tool-calling requirements and profile selection with small local models.
5. Inspect Row-Bot's learning implementation only for algorithms and lifecycle boundaries not already captured by its public architecture; avoid importing its full runtime.
6. Compare Athen with LaRuche, Hermes, Moltis, IronClaw and other shortlisted candidates using the same criteria.
7. Keep adaptive learning as a product requirement independent of foundation choice.

## Sources

- PicoClaw README and Go manifest: https://github.com/sipeed/picoclaw
- PicoClaw evolution implementation: https://github.com/sipeed/picoclaw/blob/main/pkg/evolution/runtime.go
- PicoClaw evolution bridge: https://github.com/sipeed/picoclaw/blob/main/pkg/agent/evolution_bridge.go
- PicoClaw evolution config: https://github.com/sipeed/picoclaw/blob/main/docs/guides/configuration.md
- PicoClaw tools/security configuration: https://github.com/sipeed/picoclaw/blob/main/docs/reference/tools_configuration.md
- Athen README: https://github.com/albiol2004/Athen
- Athen workspace: https://github.com/albiol2004/Athen/blob/main/Cargo.toml
- Athen risk evaluator: https://github.com/albiol2004/Athen/blob/main/crates/athen-risk/src/lib.rs
- Athen coordinator: https://github.com/albiol2004/Athen/blob/main/crates/athen-coordinador/src/lib.rs
- Athen Windows sandbox: https://github.com/albiol2004/Athen/blob/main/crates/athen-sandbox/src/windows.rs
- Athen release workflow: https://github.com/albiol2004/Athen/blob/main/.github/workflows/release.yml
- Row-Bot README: https://github.com/siddsachar/row-bot
- Row-Bot architecture: https://github.com/siddsachar/row-bot/blob/main/docs/ARCHITECTURE.md
- Row-Bot dependency manifest: https://github.com/siddsachar/row-bot/blob/main/pyproject.toml
- Sinapsis README: https://github.com/Luispitik/sinapsis
- DreamCycle README and architecture: https://github.com/kenjix217/dreamcycle
