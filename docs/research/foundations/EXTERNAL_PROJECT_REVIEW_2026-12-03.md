# External Project Review — HLNA
**Research date:** 3 December 2026  
**Scope:** Public projects that may improve HLNA's local-first assistant runtime, memory, permissions, desktop integration, inference, or user experience. This is a research shortlist, not a source-adoption approval.

## Executive conclusion

Useful projects were found. None currently justifies replacing the approved HLNA direction or importing a whole application. The most valuable result is a set of focused design references:

1. **Sentient** — strongest reference for long-running tasks, proactive work, user memory, and a unified agent loop. Its current v3 is explicitly alpha and AGPL-3.0; study architecture and tests before considering any code reuse.
2. **PersonalAI** — strongest reference for structured outputs, security-first tool/MCP gateway, document ingestion, and controllable memory. Apache-2.0, but its documented development setup targets macOS/Linux and WSL2 on Windows, and its stack is not a lightweight Windows-native baseline.
3. **SenClaw** — useful Rust-runtime reference: a single daemon, SQLite-owned state, tool permissions, human approval, scheduling, and a separately supervised desktop client. MIT, but the public project is very small/new and should be treated as an architectural experiment rather than proven production infrastructure.
4. **Wuwei** — useful reference for permission prompts and a local knowledge network that retrieves small relevant subgraphs instead of loading all project context. MIT core, but its Brain knowledge-network capability is described as hosted/member-only, so that feature is not a fully local baseline.
5. **Zanto** — close architectural analogue for a Rust/Tauri desktop client, pure-Rust core, SQLite, provider adapters, and guarded tools. MIT and early; worth revisiting when comparing implementation patterns.
6. **LobsterAI** — useful product/UX reference for document and Office artifacts, scheduled work, and multi-channel operation. MIT, but its bundled harness and broad product surface make wholesale adoption a poor fit for HLNA's narrow, auditable core.

**Recommendation:** Keep the current HLNA-owned composition root, compact provider interface, SQLite persistence, default-deny permission broker, and tiny initial tool registry. Do not change the Row-Bot proof-of-fit gate. Use these projects to inform individual design decisions and later targeted code reviews. No source code or dependencies from these projects are approved for import by this review.

## Candidate assessment

### 1. Sentient — long-running work and proactive memory
Repository: https://github.com/existence-master/Sentient

The project describes a single agent loop shared by chat, tasks, helpers, proactive behavior, and voice, with SQLite-backed state. Its feature set includes user-correctable memory, background memory maintenance, scheduled/event-triggered tasks, integrations, browser control, and sandboxed code execution. The README says v3 is alpha, tests run on Windows and Linux, and a Windows installer can be built from source.

**Potential HLNA value**
- Study the single-loop architecture and how background jobs share the same runtime and persistence.
- Study user-correctable memory and the separation between memory maintenance and permission policy.
- Review how scheduled/event-triggered work is surfaced for approval and how task state survives app restarts.
- Its documented Windows/Linux test workflow is a useful reference for future CI coverage.

**Cautions**
- The repository labels v3 alpha; do not treat its feature claims as production-hardening evidence.
- Licence is AGPL-3.0 and contributions are covered by a CLA. Treat as a design reference unless a separate licence review approves a specific reuse path.
- It is a Python engine plus desktop application, not a direct fit for the proposed Rust-owned lifecycle and broker.

**Disposition:** High-priority architecture and UX reference; no wholesale adoption.

### 2. PersonalAI — security-first tools, structured output, and knowledge
Repository: https://github.com/lucianhanga/personal-ai

PersonalAI describes a local-first assistant with streaming chat, document RAG and on-device OCR, continuously synced folders, an entity knowledge graph, controllable memory, a security-first tool/MCP gateway, and multi-agent answering. It emphasizes structured outputs and verified source provenance. The repository identifies Apache-2.0 licensing.

**Potential HLNA value**
- Study schema-first tool contracts and validation of model-produced structured output.
- Study the tool/MCP gateway's zero-trust treatment of tools, files, prompts, model output, and remote MCP servers.
- Review document ingestion boundaries: OCR/index large files locally and retrieve bounded excerpts rather than placing entire documents in model context.
- Compare its memory controls and provenance approach against HLNA's future memory design.

**Cautions**
- Its quickstart says macOS/Linux, with WSL2 on Windows; this does not establish native Windows desktop fit.
- Its described stack includes PostgreSQL/pgvector and multiple services, which is not a reason to add that infrastructure to HLNA's compact baseline.
- Public repository popularity is low; inspect code, tests, and release history before treating the implementation as mature.

**Disposition:** High-priority security and document-pipeline reference; selectively inspect, do not import the platform.

### 3. SenClaw — Rust daemon and desktop supervision
Repository: https://github.com/SenClaw/senclaw

SenClaw describes a Rust daemon that owns agents and local state in SQLite, with a Flutter desktop client supervising the daemon over HTTP/WebSocket. Its stated capabilities include tool permissions, human-in-the-loop approvals, Plan mode, DAG-based multi-agent work, scheduling, channels, and local model support. The repository lists MIT licensing and documents Windows, Linux, and macOS installation/build paths.

**Potential HLNA value**
- Compare its daemon/desktop process boundary, startup supervision, health checks, and retryable startup states with HLNA's Tauri host.
- Study the way it centralizes state and tool policy in the daemon rather than duplicating authority in the UI.
- Review its approval, plan, scheduling, and activity-history data models.
- Its Rust/SQLite organization may offer useful small patterns for lifecycle, persistence, and adapter boundaries.

**Cautions**
- The repository currently has a very small public audience and no visible release history in the inspected page; this is not evidence of broad real-world validation.
- The desktop is Flutter rather than Tauri/React, and optional model/voice capabilities have platform-specific implementations.
- No source-level audit or clean-build verification has been completed.

**Disposition:** Medium-priority architecture reference; inspect individual modules only after the HLNA core boundary is proven.

### 4. Wuwei — permission UX and local knowledge network
Repository: https://github.com/wuwei-io/wuwei

Wuwei describes an MIT-licensed local-first agent client with a self-built tool loop, model-provider adapters, and approval prompts for file writes and command execution. It also describes a concept-based local knowledge network that stores and recalls project context as relevant subgraphs rather than repeatedly loading whole documents. The README notes that its Brain knowledge-network capability is a hosted/member feature.

**Potential HLNA value**
- Study simple, understandable permission prompts and explicit per-tool approval.
- Study the knowledge-network interaction model: capture structured facts/relationships, retrieve only the relevant subset, and let the user correct or override stale knowledge.
- Consider this as a future UX reference for reusable procedures and project-specific memory.

**Cautions**
- The Brain capability is not described as a fully local feature; do not assume the strongest knowledge-network feature can be reused offline.
- The agent is aimed heavily at coding workspaces, not a complete personal assistant runtime.
- Do not conflate an MIT core licence with rights to hosted services or separately distributed assets.

**Disposition:** Medium-priority UX/design reference; no hosted dependency.

### 5. Zanto — Rust/Tauri core and permission guard
Repository: https://github.com/satyamyadav/zanto-rust

Zanto describes a Rust/Tauri desktop and CLI with a pure-Rust core, provider adapters, SQLite sessions, and tools behind a permission guard. Its feature set includes consented file/shell/web access and local or cloud models. The repository identifies MIT licensing and an early release state.

**Potential HLNA value**
- Compare its core/CLI/desktop separation and provider abstraction.
- Study its permission-guard placement and how tool execution is kept behind a narrow core API.
- Review its packaging and cross-platform build approach when HLNA reaches installer work.

**Cautions**
- Early project; no independent proof of resource use, security hardening, or long-term maintenance has been performed.
- HLNA already plans a similar separation, so the likely value is implementation comparison, not a new architectural dependency.

**Disposition:** Medium-priority code-pattern reference.

### 6. LobsterAI — artifact workflows and broad integrations
Repository: https://github.com/netease-youdao/lobsterai

LobsterAI describes an MIT-licensed desktop agent with file and Office editing, browser operation, scheduled tasks, channels, plugins, skills, and MCP. Its README says its bundled DeepSeek Harness runtime has upstream telemetry disabled and describes configurable permission presets and interactive approvals.

**Potential HLNA value**
- Study the artifact-first interaction model: editable documents, spreadsheets, presentations, charts, and browser results alongside the conversation.
- Review how schedules and messaging channels expose background task status and approvals.
- Inspect its permission presets and integration lifecycle as product-design references.

**Cautions**
- The broad surface area and bundled harness are not aligned with HLNA's thin, auditable first slice.
- “Telemetry disabled” is a project claim, not an independent network audit.
- A major feature catalogue does not establish acceptable idle resource use or security isolation.

**Disposition:** Product/UX reference; do not import the harness or broad integration set.

### 7. Thoth — Row-Bot-derived, not an independent foundation
Repository: https://github.com/tokwalabs/Thoth

Thoth describes a local-first assistant with tools, memory, workflows, voice, vision, channels, and optional cloud models. It identifies Apache-2.0 licensing, says it has no telemetry pipeline, and documents Windows/macOS installers plus Linux installation. Its GitHub page identifies it as forked from the Row-Bot repository.

**Potential HLNA value**
- Track any changes that improve the upstream Row-Bot areas already under audit: packaging, permission UX, memory, workflows, and optional feature isolation.
- Use its product comparison and setup documentation as supplementary evidence.

**Cautions**
- Because it is Row-Bot-derived, it does not provide an independent architecture alternative. Avoid double-counting inherited Row-Bot code or features as separate validation.
- Its no-telemetry and installer statements require code-level verification before reuse.

**Disposition:** Secondary Row-Bot lineage watch; not a new foundation candidate.

### 8. Kimi K3 and Colibri — model/inference options, not assistant foundations
Repositories: https://github.com/MoonshotAI/Kimi-K3 and https://github.com/JustVugg/colibri

Kimi K3 was previously reviewed as a large open-weight multimodal model with a custom licence and an official OpenAI-compatible API path. Its licence contains additional conditions for certain very large commercial services. As a hosted provider it could be an optional adapter behind explicit cloud consent, but it is not a local-first default.

Colibri was reviewed as a hierarchical inference engine that stages model experts across GPU, RAM, and NVMe and exposes compatible API endpoints. Its Kimi K3 configuration has extreme storage/RAM requirements relative to HLNA's previously described 16 GB RAM / 4 GB VRAM machine, and its documented K3 gateway currently lacks the tool-call and image-content surface needed for a general HLNA agent.

**Disposition:** Keep Kimi as a possible optional cloud provider only after terms and privacy UX review. Keep Colibri on the inference research list for smaller model configurations; do not make it a core dependency or assume K3 is practical.

## Cross-project lessons for HLNA

| HLNA area | Best references | What to carry forward |
|---|---|---|
| Agent loop and background work | Sentient, SenClaw | One authoritative runtime; background jobs re-enter the same policy and activity pipeline |
| Memory and personal context | Sentient, PersonalAI, Wuwei | User-correctable facts, explicit provenance, bounded retrieval, and separate memory maintenance from permissions |
| Tool safety | PersonalAI, SenClaw, Wuwei, Zanto | Schema validation, default-deny policy, per-tool grants, human approval, and auditable outcomes |
| Desktop lifecycle | SenClaw, Zanto | Keep the UI as a client; backend owns state, process health, and privileged operations |
| Document and artifact UX | PersonalAI, LobsterAI | Local indexing/OCR and useful editable artifacts, introduced only after the core chat slice |
| Adaptive/proactive behavior | Sentient | Add only after reliable memory, scheduling, approvals, and user controls exist |
| Inference | Colibri, Kimi K3 | Treat model execution as a replaceable adapter with explicit resource profiles and cloud consent |

## Decisions

- **No foundation change.** Continue the approved Row-Bot v5.4.0 proof-of-fit process, with LaRuche retained as the fallback.
- **No whole-project imports.** All candidates remain references until a specific module passes code, dependency, licence, privacy, Windows/Linux, and resource review.
- **Keep the first slice small.** Host/lifecycle, authenticated local IPC, Ollama-compatible streaming, SQLite conversations, default-deny broker/policy journal, and a tiny read-only tool registry remain the baseline.
- **Add later capability gates.** Memory, document indexing, proactive tasks, channels, voice, MCP, browser/computer use, and multi-agent orchestration must each be optional, separately measured, and routed through the same broker.
- **Next engineering work remains unchanged.** Generate the pinned Row-Bot import graph, run isolated clean-environment probes, and implement the staged-payload provenance manifest. This review does not satisfy those gates.

## Evidence limitations

This pass reviewed public repository READMEs, visible repository metadata, and licence declarations. Project claims about privacy, telemetry, security, performance, and feature maturity have not been independently verified by packet capture, code audit, clean build, or runtime testing. Licence declarations are screening information only; any reused file or dependency still requires exact-version and transitive-notice review.

## Primary sources

- Sentient README and licence: https://github.com/existence-master/Sentient
- PersonalAI README and licence: https://github.com/lucianhanga/personal-ai
- SenClaw README and licence: https://github.com/SenClaw/senclaw
- Wuwei README: https://github.com/wuwei-io/wuwei
- Zanto README and licence: https://github.com/satyamyadav/zanto-rust
- LobsterAI README: https://github.com/netease-youdao/lobsterai
- Thoth README and licence: https://github.com/tokwalabs/Thoth
- Kimi K3: https://github.com/MoonshotAI/Kimi-K3
- Colibri: https://github.com/JustVugg/colibri
