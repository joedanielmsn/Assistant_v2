# Lightweight Runtime and Adaptive-Learning Candidate Audit

**Date:** 30 November 2026  
**Status:** Research only. No code copied and no foundation selected.

## Executive findings

This pass adds three useful references:

1. **Athen** is a new lightweight native desktop/runtime candidate. It is Rust/Tauri-based, supports Ollama and llama.cpp, publishes a roughly 30 MB binary claim, and already has a broad but incomplete assistant feature set. It is alpha, maintained by one person, and its risk/approval architecture must not be adopted unchanged.
2. **Row-Bot (formerly Thoth)** is a strong feature and learning reference, but not a lightweight foundation. Its published Windows installer is about 420 MB, its Python dependency graph is broad, and install-count telemetry is enabled by default according to its README. Its modular optional features and learning design are worth studying selectively.
3. **Sinapsis** demonstrates a useful low-cost learning pattern: observe repeated work, detect corrections and workflow chains deterministically, promote only after evidence across sessions, load only relevant skills, and allow negative feedback to demote bad lessons. It is archived and Claude Code-specific, so use it as a design reference only.

**Conclusion:** Preserve the full HLNA feature vision, but separate capability availability from continuous resource consumption. The learning hot path should be deterministic and model-free. LLM reflection, skill proposals, embeddings, voice, browser and screen services should activate only when needed.

## 1. Athen — new lightweight whole-assistant candidate

- Upstream: https://github.com/albiol2004/Athen
- License: MIT, verified in repository LICENSE.
- Inspected: README, workspace manifest, risk evaluator, coordinator, risk types, sandbox facade, Windows sandbox, memory and voice crate manifests, release workflow.
- Architecture: Rust workspace, Tauri 2 desktop app, embedded React web UI, local/headless modes, SQLite persistence, focused crates.
- Published footprint: README claims a single native binary around 30 MB and idle tray use of a few dozen MB RAM. These are upstream claims, not independently benchmarked HLNA measurements.
- Models: Ollama and llama.cpp supported; profiles route Fast/Code/Powerful/Cheap work. Local-first operation is possible, but defaults and profile routing need further validation.
- Windows delivery: CI creates MSI and NSIS installers. Releases are currently unsigned, so SmartScreen warnings are expected.
- Linux: AppImage and distro packages; AUR package explicitly lists Arch/CachyOS. The project reports a WebKitGTK/Mesa AppImage compatibility issue on some systems, so distro packaging is preferable on affected hosts.
- Existing capabilities: agent loop, streaming/cancellation, tools, shell/files, semantic memory and knowledge graph, web search/fetch, calendar/contacts, MCP, event senses, scheduling/wakeups, subagents, encrypted credential vault, headless server and HTTP UI.
- Gaps versus HLNA: adaptive learning is not established as a feature; broad browser/computer-use automation and screen awareness are incomplete; voice is not yet a proven low-cost offline voice experience; channel coverage is limited; product is explicitly alpha.
- Resource signals: Tokio worker threads are capped to 2–4 rather than one per logical CPU. Athen is designed to keep sensing while in the tray, so enabled senses, polling cadence and idle impact need measurement. Its 22-crate workspace means binary size alone does not prove low total install size or low active memory.

### Security and architecture findings

- The risk engine uses fast rules first, then an LLM fallback for ambiguous external-origin tasks. For authenticated UserInput, the current evaluator returns a safe/read score when no rule matches. This avoids using a small model as an authorization authority, but task-level risk triage is not a substitute for a deterministic, exact-action permission broker.
- Risk scores are based on task descriptions and context. HLNA must separately authorize the exact structured tool invocation, target, arguments and side effects.
- Wake-up autonomy bands can widen coordinator decisions. Code comments state that per-action gates still apply, but every tool path must be traced before relying on that guarantee. HLNA must never let a scheduled task's broad pre-approval override a later exact-action deny or required confirmation.
- The Windows sandbox uses AppContainer and Job Objects and creates a per-execution AppContainer profile. This is promising for fresh-Windows isolation without Docker. It needs deeper review of ACL grant failure handling, process-tree/child behavior, resource limits, cleanup after abnormal termination, inherited environment/handles, network capabilities and adversarial tests.
- The sandbox exposes an explicit direct-execution level. HLNA must ensure untrusted model-generated code can never reach it through fallback or configuration mistakes.

**Assessment:** Add Athen to the whole-assistant shortlist as the strongest lightweight native candidate found in this pass. Do not select it yet. It is promising because its shell/runtime boundary is small and Rust-native, but alpha status, feature gaps, risk semantics and incomplete sandbox audit remain material.

## 2. Row-Bot (formerly Thoth) — feature and adaptive-learning reference

- Upstream: https://github.com/siddsachar/row-bot
- Architecture: https://github.com/siddsachar/row-bot/blob/main/docs/ARCHITECTURE.md
- Inspected: README, architecture document and pyproject.toml.
- Product breadth includes local Ollama and optional cloud providers, personal knowledge graph, memory recall/review, Dream Cycle refinement, skills, plugins, MCP, workflows, agents, browser and computer-use integrations, voice, channels, documents/design/code panels and multi-platform delivery.
- Published Windows installer is approximately 420 MB. Source builds require Python 3.12/3.13, uv, Git and Node 24.15+.
- Main Python dependencies include FastAPI, LangChain/LangGraph, multiple hosted-provider SDKs, networking, scheduling, graph and desktop dependencies. Voice, browser, media, local embeddings and training are optional extras. This modular-extras pattern is worth studying.
- README states install-count telemetry is enabled by default and can be disabled. HLNA's no-telemetry requirement means a direct fork would require removal and regression guards.
- It is a broad, evolving product with significant fork-divergence and dependency-maintenance risk.

### What to borrow conceptually

- One assistant surface across conversations, workspaces, tasks, memory and tools.
- Memory review/refinement separate from raw conversation history.
- Durable skills/workflows installed and loaded progressively.
- Recoverable parent/child runs rather than ad hoc parallel agents.
- Central cancellation across provider streams, subprocesses, browser/voice work and child runs.
- Model-aware context budgeting and progressive tool/skill catalogs.
- Learning proposals that are inspectable, reversible and separately permissioned.

**Assessment:** Keep Row-Bot as a high-value feature and UX reference, not the default lightweight runtime. Its packaging and dependency breadth conflict with HLNA's target unless selective extraction proves worthwhile.

## 3. Sinapsis — deterministic learning design reference

- Upstream: https://github.com/Luispitik/sinapsis
- License: MIT.
- Status: archived and unmaintained since 21 August 2026.
- Designed specifically for Claude Code; hooks and tool taxonomy do not transfer directly.
- README documents a model-free hot path: observation, activation and learning use shell/Node scripts rather than an LLM call on every tool event.
- Useful pattern detectors include corrections, error/fix sequences, workflow chains, repeated behavior across sessions and agent patterns.
- Documented promotion threshold: at least five occurrences across at least three distinct sessions. Users can downvote/demote an instinct. It also documents draft/confirmed/permanent confidence states, secret scrubbing, path-traversal protection, per-tool relevance filtering and bounded prompt injection.
- README records historical defects and an explicit archive notice.

**Assessment:** Strongest lightweight adaptive-learning design reference found in this pass. Much of learning can be model-free: count evidence, detect repeated structures, store candidate rules, track confidence, retrieve narrowly, and let the user correct or demote them.

## 4. DreamCycle — guarded model-improvement reference

- Upstream: https://github.com/kenjix217/dreamcycle
- License: Apache-2.0; alpha (0.3.2 at inspection).
- Requires PostgreSQL with pgvector for its memory fabric. Embeddings and LoRA training are optional extras; training adds PyTorch, Transformers, PEFT and Accelerate.
- Lifecycle: record interaction, retrieve relevant memory, explicitly review data, build train/evaluation splits, train candidate adapter, evaluate against baseline, promote only when gates pass, retain rollback.
- Its architecture distinguishes prompt/memory improvement from actual model-weight updates. Training completion alone is not proof of improvement.
- Too heavyweight and operationally complex for HLNA's always-on core, especially on 4 GB VRAM. Useful as a reference for review gates, held-out evaluation, atomic promotion and rollback if HLNA later offers optional model adaptation.

## 5. Proposed HLNA adaptive-learning design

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

## 6. Resource-aware architecture consequences

- One shared model service and request queue for chat, tool use, reflection and specialist agents.
- One active primary agent loop; specialist work bounded and sequential by default.
- No duplicate model server, vector database, browser or memory engine per feature.
- Keep shell and core storage lightweight; install/download optional feature packs on demand.
- Voice, browser, screen capture, OCR, messaging bridges and background monitors separately activatable.
- Prefer OS events to tight polling loops.
- Stop and release browser, capture, audio and worker resources after tasks.
- Apply CPU/RAM/VRAM-aware concurrency and pause policies.
- Measure idle and active footprint separately; package size is not a proxy for runtime efficiency.

## 7. Updated candidate positioning

| Project | Role | Decision |
|---|---|---|
| Athen | Lightweight Rust/Tauri whole-assistant candidate; Windows + CachyOS packaging; sandbox/risk reference | Add to finalist comparison; no selection |
| Row-Bot | Broad feature, memory, skills, workflow and learning UX reference | Do not adopt wholesale as lightweight foundation |
| Sinapsis | Model-free observation/pattern-learning design | Archived; design reference only |
| DreamCycle | Reviewed training data, evaluation, adapter promotion and rollback | Optional future advanced-learning reference; not core |
| Hermes Agent | Capability and adaptive-agent reference | Feature reference, not assumed runtime |

## 8. Next audit tasks

1. Trace Athen's exact per-tool approval path across user chat, MCP, senses, wake-ups, subagents and shell/filesystem tools.
2. Complete Windows AppContainer review: ACL failure semantics, environment/handle inheritance, resource caps, child process containment, abnormal cleanup and adversarial tests.
3. Measure Athen's Windows package and idle/active memory if it remains a finalist; upstream claims are not measurements.
4. Inspect Athen's Ollama defaults, tool-calling requirements and profile selection with small local models.
5. Inspect Row-Bot's learning implementation only for algorithms and lifecycle boundaries not already captured by its public architecture; avoid importing its full runtime.
6. Compare Athen with LaRuche, Hermes, Moltis, IronClaw and other shortlisted candidates using the same criteria.
7. Keep adaptive learning as a product requirement independent of foundation choice.

## Sources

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
