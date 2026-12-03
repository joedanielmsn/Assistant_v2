# HLNA — Reuse-First Foundation and Source Adoption Audit

**Research date:** 3 December 2026  
**Repository:** `joedanielmsn/Assistant_v2`  
**Baseline:** `main` at `078cd91777200374f7cdfc198e1df3938fe9e21b`  
**Scope:** Re-evaluate whether HLNA should adopt an established assistant application/runtime instead of continuing to implement major subsystems itself.  
**Status:** Research and source-screening only. No application code is copied, replaced, or removed by this change.

## 1. Decision summary

The current development strategy has drifted too far toward implementing assistant infrastructure inside HLNA. That is not the user's intended approach.

**New governing rule: reuse first; build only the integration and product-specific gaps.**

Before implementing another capability (including the proposed system-information skill), compare whole-app and agent-runtime candidates at source level. The current working Windows build must remain intact as the fallback while this evaluation happens.

The strongest whole-product candidates to evaluate first are:

1. **Hermes Agent + Hermes Desktop** — strongest maturity and breadth signal. It now has an official native desktop app, native Windows support, shared agent/memory/skills across surfaces, MIT licensing, a very large user/developer community, and a stable release published 2 December 2026. It is the most important candidate missing from the previous foundation review.
2. **Row-Bot v5.4.0** — strongest existing personal-assistant fit among the already-audited candidates, Apache-2.0, active development, and the user's previously approved conditional direction. Its source and release payload are large, and its dependency graph needs selective adoption.
3. **LaRuche v1.7.0** — retain as a technical reference, not an automatic fallback. Its Rust architecture and compact Windows release are attractive, but its small public footprint, release activity, and MPL-2.0 licence need to be reflected accurately.

No candidate is selected by this audit alone. The next step is a bounded proof-of-fit comparison of Hermes and Row-Bot, not another HLNA feature implementation.

## 2. Current HLNA baseline: what already exists

The current app is a working Windows proof, not a blank repository:

- Tauri v2 desktop host and a separate Helena Overlay window.
- Rust-owned sidecar lifecycle and bounded JSONL IPC.
- Bundled CPython runtime.
- Python host composition root, Ollama adapter and streaming chat.
- SQLite conversation persistence.
- Host-owned Focused/Gaming model profiles and model assignment.
- Default-deny capability broker and SQLite audit log.
- Bounded Ollama tool-call loop and opt-in Calculation skill.
- User-confirmed Windows installation, chat replies, Calculation skill and conversation persistence after restart.

The existing implementation is comparatively narrow, but it already duplicates the beginnings of provider orchestration, tool dispatch, skill selection, storage, process management and UI. **Do not expand these custom subsystems until the foundation comparison decides which ones should be replaced by upstream implementations.**

Keep the current installed build usable during evaluation. Do not remove or overwrite it.

## 3. Whole-application candidates

The following metadata is a screening snapshot, not a quality or security certification. Stars, forks, release cadence and package size are indicators only.

| Candidate | Evidence checked on 3 Dec 2026 | Advantages | Main concerns | Disposition |
|---|---|---|---|---|
| [Hermes Agent + Desktop](https://github.com/NousResearch/hermes-agent) | MIT; stable v0.23.6 published 2 Dec; approx. 268k stars / 61k forks; native Windows desktop; repository about 1.59 GB and 30,638 tree entries | Broad agent, skills, memory, scheduling, subagents, provider support, native desktop; unusually strong maintenance/community signal | Electron desktop; desktop build requires Node >=26; large repository; Python runtime/dependency payload; security policy explicitly says OS isolation—not in-process approval heuristics—is the security boundary; actual idle/resource cost on HLNA target hardware unmeasured | **Priority 1 proof-of-fit** |
| [Row-Bot v5.4.0](https://github.com/siddsachar/row-bot/tree/29f38e47f76e41ba86e866b5d91454f4fd4899c1) | Apache-2.0 at pinned revision; approx. 1.7k stars / 208 forks; v5.4.0 released 29 Nov; Windows installer about 433.8 MB; repository about 355 MB | Closest existing personal-assistant feature set; approvals, memory, learning, workflows, browser/computer use, voice, channels and local providers | Large runtime payload and dependency graph; some features pull LangChain/LangGraph, NumPy/NetworkX and optional heavyweight stacks; exact capability enforcement and payload/licence gates remain; no HLNA source has been imported | **Priority 2 proof-of-fit** |
| [LaRuche v1.7.0](https://github.com/infinition/LaRuche/tree/v1.7.0) | Rust; v1.7.0 released 14 Sep; approx. 35 stars / 1 fork; last push observed 21 Sep; Windows Bureau installer about 13.9 MB; checked LICENSE file is MPL-2.0 | Compact Rust-oriented local assistant, SQLite memory, agent loop, browser/computer features | Small public footprint and slower recent activity than the leading candidates; GitHub API license metadata returned NOASSERTION while LICENSE text says MPL-2.0; exact source paths and dependencies still need review | **Reference / reserve candidate; not a presumed fallback** |
| [Sentient v3](https://github.com/existence-master/Sentient) | AGPL-3.0; v3.0.0-beta.1; approx. 736 stars / 140 forks; Windows installer about 257.8 MB; README explicitly labels v3 alpha | Strong personal-assistant feature coverage: one loop for chat/tasks/voice, user-correctable memory, scheduled work and skills | Alpha; AGPL-3.0 distribution implications; installer and stack footprint; not yet source-audited for HLNA's threat model | Architecture reference unless licence and maturity gates change |
| [Goose / oi-kit](https://github.com/block/goose) | Apache-2.0; prior inspected Goose release v1.61.1 Windows installer about 155.9 MB; oi-kit agent crate is alpha-versioned | Established agent ecosystem; Rust runtime option, Ollama provider and explicit approval operation extension point | oi-kit is alpha; approval is optional and must be enforced by the host; leaves UI, storage, lifecycle and product assembly to HLNA | Runtime donor candidate, not whole-app first choice |
| [Interpreter Workstation](https://github.com/openinterpreter/interpreter-workstation) | Apache-2.0; v0.2.275 published 3 Dec; approx. 52 stars / 10 forks; Windows installer about 831.5 MB | Mature-feeling artifact/workstation UX, approvals, Windows UIA and extensive packaging evidence | Very large installer/runtime; Electron and broad build surface; not a lightweight baseline | Selective UX/reference only |
| [Conduit](https://github.com/runningpixels/conduit) | AGPL-3.0; v1.0.0-rc.41; approx. 8 stars / 1 fork; Windows installer about 21.4 MB | Tauri + Rust + React, local SQLite, workflows and approval inbox; compact installer | Release-candidate maturity and very small adoption signal; AGPL-3.0; security and platform isolation need independent proof | Watchlist, not an established foundation |
| [PersonalAI](https://github.com/lucianhanga/personal-ai) | Apache-2.0; latest GitHub release observed v0.8.3; approx. 1 star / 2 forks; README quickstart says macOS/Linux and WSL2 on Windows | Structured-output-first, security-first tool/MCP gateway, document RAG and controllable memory | Very early adoption; PostgreSQL/pgvector and service-heavy setup; no native Windows baseline established; README/release version discrepancy | Design/code reference only |

### 3.1 Hermes: why it must be re-evaluated

Hermes was previously treated mainly as a CLI/backend project. The current repository contains an official desktop application:

- `apps/desktop` is an Electron application with a React renderer.
- Its README says it uses the same agent, skills, memory and history as the CLI/gateway.
- It supports Windows, macOS and Linux; Windows packaging uses MSIX.
- The desktop package declares Node >=26. HLNA's current development machine was last verified on Node 24.15.0, so source-building Hermes would require a toolchain change.
- The root Python project supports Python >=3.11 and <3.15 and pins direct core dependencies exactly; optional integrations are separated into extras.
- The repository is extremely large. The latest release metadata showed v0.23.6 at commit `a6d60eda2aa6d0bf59189a79647ca8e35600a141`.
- Its SECURITY.md is unusually explicit: the OS is the actual isolation boundary against an adversarial model. Approval gates and scanners are in-process heuristics, not containment. The default terminal backend runs on the host; container/whole-process isolation must be deliberately configured.

This is a strong candidate for **whole-product adoption or a maintained fork**, not an automatic source-code donor. A proof must establish local Ollama behaviour, default-off cloud/network integrations, privacy/telemetry posture, tool isolation, idle memory, active memory, installer size and UI suitability. Do not assume its breadth means it is lightweight.

## 4. What should be reused instead of reimplemented

| HLNA area | Preferred source(s) to inspect | Reuse strategy | HLNA-specific work that may remain |
|---|---|---|---|
| Agent loop, tool orchestration, retries and context management | Hermes Agent; Row-Bot; Goose oi-kit | Prefer one complete upstream execution engine; do not maintain multiple loops | Thin adapter to HLNA UI and permission boundary, if required |
| Skills and skill discovery | Hermes Skills Hub / Agent Skills standard; Row-Bot skill and app catalogs | Reuse existing skill format, metadata, provenance and discovery; do not invent another catalog | HLNA trust policy, curated defaults and UX |
| Memory and recall | Hermes memory providers; Row-Bot memory/knowledge graph; Sentient memory design | Reuse an established memory subsystem if its local storage, edit/delete controls and dependencies fit | User consent, data ownership and HLNA settings integration |
| Long-running tasks and scheduling | Hermes scheduler; Row-Bot goals/workflows; Sentient task engine | Reuse one durable task engine rather than build a custom scheduler | HLNA task presentation and approval routing |
| Permissions and activity | Hermes approval UI/gate; Row-Bot approvals/activity; Goose approval operation | Reuse UI and tested state models where possible; inspect enforcement paths before adoption | A single host-enforced policy authority and OS sandbox integration |
| Local model providers | Hermes provider adapters; Row-Bot provider adapters; Goose Ollama provider | Reuse a mature Ollama/provider adapter instead of extending HLNA's custom protocol implementation by default | Provider selection UI and profile defaults |
| Browser automation | Existing browser engine from selected foundation; Playwright as a separate candidate | Adopt one maintained browser engine and its lifecycle | HLNA action approvals, session visibility and target scoping |
| Windows computer use | Microsoft UI Automation / WinApp CLI as a reference; LaRuche Windows adapter | Prefer OS-native accessibility APIs and a maintained adapter over custom input code | Brokered typed actions and visible stop controls |
| Linux KDE Wayland | XDG Desktop Portal; [lamco-portal](https://github.com/lamco-admin/lamco-wayland/tree/master/crates/lamco-portal) | Reuse a portal client instead of writing D-Bus/PipeWire plumbing | Consent lifecycle and HLNA action policy |
| Voice | Existing voice subsystem in selected foundation; sherpa-onnx/Kokoro candidates | Reuse engines and model adapters; keep optional and separately packaged | Helena's voice/personality settings and UI |
| Desktop UI primitives | Selected foundation's UI; mature component libraries where needed | Reuse working components and interaction patterns instead of hand-building controls | HLNA visual identity and distinctive overlay |

## 5. Specific source-level findings already available

### Row-Bot

The pinned Row-Bot import-graph report is useful and must be used to avoid treating the whole repository as one indivisible dependency:

- Its Ollama provider has a six-module unconditional internal import closure; probe that boundary separately before adopting.
- Its agent module has a 38-module unconditional closure and includes LangChain/LangGraph.
- Its thread layer imports LangGraph SQLite checkpointing.
- Its knowledge graph eagerly depends on NetworkX and NumPy.
- Its MCP runtime has a larger Pydantic/LangChain dependency boundary.
- The voice coordinator is a particularly isolated standard-library-only module, but the complete voice stack is not thereby dependency-free.

Reference: [ROW_BOT_IMPORT_GRAPH_FINDINGS_2026-12-03.md](ROW_BOT_IMPORT_GRAPH_FINDINGS_2026-12-03.md).

### Hermes

Initial source inspection confirms:
- A dedicated approval package with command scanning, provenance, human approval and gateway transport.
- A dedicated memory manager/provider interface and a skills hub.
- A native desktop application that shares the same backend state.
- A documented security model that requires OS-level isolation for adversarial model output.

The exact execution path, default tool exposure, sandbox configuration, memory storage boundary, telemetry/network behaviour and Windows installer footprint still require focused source-level verification. No Hermes code is approved for copying by this document.

### Goose / oi-kit

The previously inspected `oi-kit-agent` exposes an ordered operation/state-machine model, approval operation, cancellation and compaction. Approval is optional: the host must explicitly insert and enforce the approval operation. Dropping a future cannot undo external side effects or reliably stop blocking work already started. It is a runtime candidate, not a complete permission centre.

## 6. Recommended evaluation sequence

### Gate A — establish current facts

- Keep `main` as the canonical active baseline.
- The current `main` head is `078cd91777200374f7cdfc198e1df3938fe9e21b`.
- `integration/row-bot-v5.4.0` is two commits behind `main` at `62bf4aa37f7af8f92963a9d5d8f0478ed5a99082`; do not assume it is synchronized.
- PR #5 remains open against the older integration branch. Its handoff content overlaps with later main-branch documentation and must be reconciled before merge or closure.
- Do not force-push, merge, or discard the old branch's history.

### Gate B — Hermes and Row-Bot proof-of-fit

For each candidate, pin an exact immutable release commit and inspect:
1. Build/install path for Windows and whether it works without cloud accounts or model downloads.
2. Default provider, tool and network behaviour; confirm cloud integrations are off unless configured.
3. Exact tool execution and approval path, including denial parity and background tasks.
4. OS isolation options and what is actually isolated (shell, files, plugins, MCP, browser, code execution).
5. Conversation and memory storage locations, export, editing and deletion controls.
6. Telemetry, update checks, analytics and outbound connections.
7. Core and optional dependency closure; startup, idle and active resource usage.
8. Clean install, upgrade, shutdown, crash recovery and uninstall.
9. Licence and notice obligations for the exact source paths, dependencies, assets and models.
10. Whether the existing HLNA visual identity and separate Helena Overlay can be retained without rebuilding the whole app.

Do not run a new model benchmark campaign. Use the already-confirmed Ollama setup and a small number of fixed functional checks only after a candidate passes static review.

### Gate C — make one explicit foundation decision

Choose one of:
- **Adopt/fork Hermes Desktop + Agent** as the product base, if its resource use, security posture, local-only configuration and desktop workflow pass.
- **Adopt Row-Bot more substantially** if its source can be staged selectively, its Windows payload can be slimmed without breaking functionality, and its capability boundaries pass.
- **Use a focused runtime such as oi-kit** only if neither whole application is a fit and the remaining product assembly is demonstrably smaller than adopting one of the whole apps.
- **Retain the current HLNA shell as a thin integration host** only if no upstream base wins. Do not use this as permission to keep writing a custom agent engine, memory system, task scheduler, browser engine and voice stack.

### Gate D — import with provenance

Before copying or vendoring any source:
- Pin the exact upstream tag/commit.
- Record the exact paths and file-level license.
- Audit transitive dependencies, assets, models, generated files and submodules.
- Preserve copyright/license/NOTICE material.
- Record all local modifications and a repeatable update/replace strategy.
- Add upstream provenance and hash information to the source reuse register.
- Keep imported source isolated behind a narrow adapter where practical.

## 7. Work explicitly paused

Until Gates A–C are complete:
- Do not implement the system-information skill.
- Do not add another custom tool loop, skill runtime, memory store, scheduler, browser engine or voice engine.
- Do not add third-party skill execution.
- Do not copy source merely because it is Apache/MIT; verify exact files and dependencies.
- Do not replace the working installer or change the user's local Ollama models/settings.
- Do not merge a foundation pivot without a documented comparison and user-visible decision.

The current Calculation skill and working chat remain available as the baseline.

## 8. Acceptance criteria for this audit

This audit is considered complete when:
- Hermes and Row-Bot have exact pinned source revisions and comparable Windows proof-of-fit evidence.
- The full-app versus runtime-only reuse decision is documented.
- The selected foundation has a realistic resource profile for a 16 GB RAM / 4 GB VRAM class machine.
- Security boundaries and default tool permissions are verified from source, not inferred from marketing copy.
- Every imported component has a provenance and licence record.
- A migration plan preserves the user's working Windows build until the replacement is verified.

## 9. Primary sources

- Hermes Agent repository: https://github.com/NousResearch/hermes-agent
- Hermes release v0.23.6: https://github.com/NousResearch/hermes-agent/releases/tag/v0.23.6
- Hermes desktop README: https://github.com/NousResearch/hermes-agent/blob/a6d60eda2aa6d0bf59189a79647ca8e35600a141/apps/desktop/README.md
- Hermes security policy: https://github.com/NousResearch/hermes-agent/blob/a6d60eda2aa6d0bf59189a79647ca8e35600a141/SECURITY.md
- Row-Bot v5.4.0 pinned source: https://github.com/siddsachar/row-bot/tree/29f38e47f76e41ba86e866b5d91454f4fd4899c1
- LaRuche v1.7.0: https://github.com/infinition/LaRuche/tree/v1.7.0
- Sentient: https://github.com/existence-master/Sentient
- Goose: https://github.com/block/goose
- Interpreter Workstation: https://github.com/openinterpreter/interpreter-workstation
- Conduit: https://github.com/runningpixels/conduit
- PersonalAI: https://github.com/lucianhanga/personal-ai


## 10. User's clarified product target — Hermes-inspired, laptop-efficient HLNA

The user has now confirmed that they have personally evaluated Hermes, strongly like its adaptive systems, agentic interface, learning approach, skills and tool libraries, but consider its overall resource demands too high for their ordinary laptop. The target is therefore **not a blind Hermes replacement or a pixel-for-pixel clone**. It is an HLNA product that adopts the strongest Hermes interaction and capability patterns while keeping execution and background resource use practical on mainstream laptop hardware.

### 10.1 Product principle

**Hermes-like capability and experience; substantially more selective resource use.**

Do not equate feature count with simultaneously running subsystems. Prefer:
- One primary agent/model session by default.
- Skills and tool definitions discovered progressively; load full instructions and references only when relevant.
- Local, structured memory with selective retrieval rather than injecting all history into every prompt.
- Learning from user-approved corrections, preferences and successful workflows; do not require continual model-weight training.
- Event-driven background work, bounded queues and explicit schedules rather than always-on polling or always-running agents.
- Sequential subtask execution by default; parallel agents are opt-in and concurrency-limited.
- Small, explicit tool schemas; only expose tools relevant to the current task.
- Hardware-aware profiles controlling model, context, concurrency and optional subsystems.
- Optional heavyweight capabilities installed separately and disabled until requested.
- Clear resource visibility and user control over background work.

### 10.2 Hermes source patterns worth adapting

Inspection at immutable Hermes commit `a6d60eda2aa6d0bf59189a79647ca8e35600a141` found several concrete patterns more valuable than copying its entire runtime:

1. **Progressive skill disclosure** — `tools/skills_tool.py` documents a directory-based skill contract: a `SKILL.md` with metadata/instructions plus optional references, templates, assets and scripts. `skills_list` returns only name/description; `skill_view` supplies full content and linked files. It also has bounded discovery caching. This is a strong design pattern for keeping prompt/context cost low.
2. **Skill trust/provenance** — `hermes_cli/skills_hub.py` distinguishes builtin, trusted, community and local sources and exposes source metadata such as repository/detail/index URLs. HLNA should reuse the concept of source-aware discovery and trust labels, not automatically import remote skills or trust their scripts.
3. **Memory provider abstraction** — `agent/memory_manager.py` fans memory hooks out to providers, restricts external provider registration, bounds background calls and prefetch timeouts, and has explicit stuck-provider admission controls. Reuse the provider contract and bounded-failure patterns if licence and dependency checks pass; do not copy a large subsystem wholesale without tracing its call graph.
4. **Security boundary caveat** — Hermes' own security policy says in-process approval/scanning is not isolation. Any adopted skill scripts, terminal tools, plugins, MCP tools or computer-use actions need a real OS isolation boundary appropriate to their authority. Skill provenance alone does not make code safe.

### 10.3 HLNA target architecture implications

| Area | Target design | Resource strategy |
|---|---|---|
| Agent | One capable primary agent with durable task state | No always-on agent swarm |
| Skills | Standard, modular skill packages with metadata, instructions and references | Progressive disclosure and on-demand loading |
| Tools | Reusable, typed tool providers with provenance and policy | Per-task tool exposure; bounded calls/timeouts |
| Memory | Pluggable local memory provider and retrieval | Small relevant context, not entire history |
| Learning | Approval-aware preference/workflow learning with review and rollback | Store compact structured learnings; no mandatory fine-tuning |
| Tasks | Durable task queue with checkpoints and cancellation | Event-driven execution; sequential by default |
| Adaptive profiles | Hardware-aware model/context/concurrency profiles | One primary model; optional features remain unloaded |
| Interface | Agentic task/mission view, tool activity, approvals and intervention | Reuse mature UI patterns; avoid background animation/process overhead |

### 10.4 Acceptance criteria for a Hermes-inspired HLNA

A foundation or subsystem is a good fit only if it can support:
- Local Ollama operation without mandatory cloud accounts or paid APIs.
- Progressive skill loading and source/trust metadata.
- User-approved learning and inspectable/editable memory.
- Structured tool calls, visible activity and durable task state.
- Explicit pause/cancel/recovery and permission enforcement.
- Optional rather than mandatory multi-agent, browser, voice and knowledge subsystems.
- Practical idle and active memory/CPU/GPU use on the user's reported 16 GB RAM / 4 GB VRAM laptop class.
- No silent telemetry or outbound data egress; any update checks and optional network features must be documented and controllable.

The resource budget must be measured from real Windows builds; do not promise a numeric idle or active budget before measurement. Do not restart broad model benchmarking. Use a small fixed functional proof after static review.

### 10.5 Updated foundation decision

Hermes remains the **reference product and priority source-pattern donor**, but its complete Electron + agent stack is not the default adoption choice. The next comparison should test whether its agent/skill/memory components can be reused independently, and whether Row-Bot provides a more efficient host foundation. Also consider focused mature libraries where they avoid importing an entire large subsystem.

The preferred result may be a thin HLNA desktop shell plus one established agent runtime and selected Hermes-style skill/memory components. This is a hypothesis to test, not a preselected architecture. Do not begin feature implementation until the source-level and resource proof supports it.


## 11. Focused source inspection — adaptive learning, skills, tools and memory

This section records the next source-level pass at the exact pinned revisions above. It distinguishes reusable concepts from code that is safe and economical to import directly.

### 11.1 Row-Bot adaptive learning: strongest functional donor

Pinned source: `siddsachar/row-bot@29f38e47f76e41ba86e866b5d91454f4fd4899c1`.

The Learning feature is explicitly marked preview in the source. It is materially more than memory or fine-tuning:

- Captures the user's own work and correction signals (Teach, retry, stop, failure and denied action) into a local learning record.
- During quiet hours, looks for recurring problems and drafts one of three change types: a lesson, a way of working, or a new/updated skill.
- Tests proposed changes against the same assistant without the change, at equal budgets, on held-out/unseen tasks. The implementation uses hidden corrected work, task packs and repeat runs.
- Presents passing changes for user review, with edit/retest, decline and undo paths. An optional automatic-apply mode exists, but the default is Ask first.
- Explicitly excludes changes to approvals, tools, permissions, spending and who can reach the assistant. Proposed content is checked for attempts to add recipients, links, credentials or permissions.
- Experimental learning (practice tasks, quick questions and comparison of learning strategies) is opt-in.
- Uses the configured default model for learning calls and exposes a monthly token limit (default 2M); local-model calls are not counted against that token limit, but they still consume local compute.
- Learning can be paused or disabled; it has separate delete-data controls and per-chat exclusions. Capture includes secret redaction before content is written.

**Hardware finding:** the optional personal-model training is not a viable target for this laptop. Row-Bot's own pinned documentation says on-device training needs an NVIDIA GPU with at least 16 GB and running a trained model needs at least 8 GB. The user's reported RTX 3050 Laptop GPU has 4 GB. Do not adopt or attempt to run this training engine. The rest of the Learning feature does not require that personal-model training engine; it uses the configured assistant model to draft and test changes.

**Resource/dependency finding:** Row-Bot's root `pyproject.toml` declares a broad mandatory dependency set, including LangChain, LangGraph, multiple hosted-provider SDKs, NetworkX, NumPy, APScheduler and other integrations. The optional personal-model training engine is separately installed and documented as approximately 2.2 GB of Windows wheels, plus a separate Python runtime, llama.cpp tools and model weights. Optional training is therefore not part of a lightweight HLNA baseline. The learning subsystem itself is tightly integrated with Row-Bot's agent, evolution, evaluation, redaction, task and data-path contracts; a wholesale copy would bring substantial coupling and would not be a small drop-in library.

**Disposition:** Row-Bot is the strongest source reference for the *behaviour and evaluation discipline* of adaptive learning. Do not transplant the whole Learning package until its exact module closure and dependencies are measured. Prefer a staged extraction of the low-cost correction → proposal → held-out evaluation → user approval/undo workflow. Keep learning opt-in in HLNA, never record all conversations by default, and never allow learning to modify tool permissions or security policy.

Primary pinned sources:
- [Learning overview](https://github.com/siddsachar/row-bot/blob/29f38e47f76e41ba86e866b5d91454f4fd4899c1/docs-site/docs/learning/index.mdx)
- [How Row-Bot learns](https://github.com/siddsachar/row-bot/blob/29f38e47f76e41ba86e866b5d91454f4fd4899c1/docs-site/docs/learning/how-row-bot-learns.mdx)
- [Learning changes and tests](https://github.com/siddsachar/row-bot/blob/29f38e47f76e41ba86e866b5d91454f4fd4899c1/src/row_bot/learning/changes.py)
- [Learning settings](https://github.com/siddsachar/row-bot/blob/29f38e47f76e41ba86e866b5d91454f4fd4899c1/docs-site/docs/settings/learning.mdx)
- [Personal model hardware requirements](https://github.com/siddsachar/row-bot/blob/29f38e47f76e41ba86e866b5d91454f4fd4899c1/docs-site/docs/learning/personal-model.mdx)
- [Learning engine payload and telemetry audit](https://github.com/siddsachar/row-bot/blob/29f38e47f76e41ba86e866b5d91454f4fd4899c1/docs/LEARNING_ENGINE_TELEMETRY.md)

### 11.2 Hermes: best low-overhead skill lifecycle and curation patterns

Pinned source: `NousResearch/hermes-agent@a6d60eda2aa6d0bf59189a79647ca8e35600a141`.

Hermes provides three complementary patterns:

1. **Agent Skills-compatible packages.** A skill is an on-demand `SKILL.md` document with metadata and instructions, plus optional `references/`, `templates/`, `assets/` and `scripts/`. Discovery returns short names/descriptions first; the full document and supporting files are loaded only when selected. This is a strong, portable format for HLNA. Skill instructions are not themselves permissions. Script-bearing skills are executable code and must not be run merely because a skill was discovered or installed.
2. **Curator and usage lifecycle.** Hermes records skill usage separately from user-authored skill files. Its curator deterministically marks unused agent-created skills stale and archives old ones (recoverably, never deleting them), and may spawn an auxiliary-model review to propose consolidations or patches. It runs after inactivity rather than on every message. This is a good low-overhead library-maintenance model, but LLM review should be optional and all proposed edits should be inspectable and reversible.
3. **Bounded memory.** Hermes' built-in memory separates agent notes from the user profile, keeps strict character limits, loads a frozen snapshot at session start and supports explicit add/patch/remove. This is inexpensive and easy to inspect. It is a useful starting layer; semantic retrieval and external memory providers can remain optional.

The desktop's learning journey visualizes skills and memory, but it is not equivalent to Row-Bot's hidden-test learning loop. Hermes' self-improvement loop creates skills from experience and the curator maintains them; Row-Bot's Learning system adds a more explicit proposal/evaluation/approval process. HLNA can combine these patterns rather than claim one project already supplies the whole desired learning experience.

Hermes source references:
- [Skills system](https://github.com/NousResearch/hermes-agent/blob/a6d60eda2aa6d0bf59189a79647ca8e35600a141/website/docs/user-guide/features/skills.md)
- [Curator](https://github.com/NousResearch/hermes-agent/blob/a6d60eda2aa6d0bf59189a79647ca8e35600a141/website/docs/user-guide/features/curator.md)
- [Persistent memory](https://github.com/NousResearch/hermes-agent/blob/a6d60eda2aa6d0bf59189a79647ca8e35600a141/website/docs/user-guide/features/memory.md)
- [Skill progressive disclosure implementation](https://github.com/NousResearch/hermes-agent/blob/a6d60eda2aa6d0bf59189a79647ca8e35600a141/tools/skills_tool.py)
- [Skill usage and provenance](https://github.com/NousResearch/hermes-agent/blob/a6d60eda2aa6d0bf59189a79647ca8e35600a141/tools/skill_usage.py)
- [Memory provider interface](https://github.com/NousResearch/hermes-agent/blob/a6d60eda2aa6d0bf59189a79647ca8e35600a141/agent/memory_provider.py)

### 11.3 Row-Bot progressive tool/skill discovery: strong design, mixed direct-reuse fit

Row-Bot's documented progressive discovery keeps only common tools bound on every turn. Less-used tools are found through `tool_search` / `tool_invoke`; relevant skills are found and loaded through `skill_search` / `skill_load`. Discovery must not enable disabled integrations or bypass profile filtering, execution budgets, prompt-injection handling or approval rules. Skill activation is task-scoped and bounded (up to five auto-loaded skills per task in the inspected docs).

The high-level approach is excellent for smaller local models because it reduces the tool-schema and skill-instruction context sent on every request. However, Row-Bot's full discovery adapters depend on LangChain StructuredTool and Pydantic, and integrate with Row-Bot's own profile and agent-budget systems. Do not import those adapters wholesale.

**Concrete low-dependency reuse candidate:** `src/row_bot/capability_search.py` is a provider-neutral lexical search module shared by Row-Bot's tool and skill discovery. Its entire import list is Python standard library only (collections, dataclasses, functools, math, re and typing). Its tests cover exact/prefix/substring tiers, aliases, deterministic ties, stemming, bounded result counts and unrelated-query false positives. It has no provider, network or telemetry dependency. This is the first concrete code-level donor to evaluate for direct vendoring into HLNA, subject to retaining the Row-Bot Apache-2.0 license and attribution. The larger `tools/discovery.py` and `skill_discovery.py` adapters are not drop-in because of their LangChain/Pydantic/agent contracts.

Pinned references:
- [Capability search implementation](https://github.com/siddsachar/row-bot/blob/29f38e47f76e41ba86e866b5d91454f4fd4899c1/src/row_bot/capability_search.py)
- [Capability search tests](https://github.com/siddsachar/row-bot/blob/29f38e47f76e41ba86e866b5d91454f4fd4899c1/tests/subsystem/tools/test_capability_search.py)
- [Progressive tools and skills](https://github.com/siddsachar/row-bot/blob/29f38e47f76e41ba86e866b5d91454f4fd4899c1/docs-site/docs/guides/progressive-tools-and-skills.mdx)
- [Tool discovery adapter](https://github.com/siddsachar/row-bot/blob/29f38e47f76e41ba86e866b5d91454f4fd4899c1/src/row_bot/tools/discovery.py)
- [Skill discovery adapter](https://github.com/siddsachar/row-bot/blob/29f38e47f76e41ba86e866b5d91454f4fd4899c1/src/row_bot/skill_discovery.py)

### 11.4 Memory trade-offs

Row-Bot's memory/knowledge model separates conversation history, structured memories, documents, a knowledge graph and generated wiki pages. It supports lexical, vector and graph retrieval, provenance, correction and a dream-cycle consolidation process. Its knowledge graph eagerly imports NetworkX and NumPy according to the existing static import audit; local embedding support is an optional dependency group. This is powerful but too much to make mandatory in the first HLNA memory release.

Hermes' bounded Markdown memory is much lighter and human-readable, but has a smaller built-in retrieval model. HLNA should begin with a small, inspectable local memory store and a provider interface, then add optional semantic retrieval if measurement demonstrates value. Do not copy a graph database or embedding stack into the always-on baseline.

### 11.5 Agentic interface: what is reusable

Hermes Desktop and Row-Bot both provide proven interaction patterns (live tool activity, task/subagent status, skill activation receipts, approval cards, task histories, pause/stop and recovery). Their desktop shells are deeply coupled to their respective Electron/gateway or webview/client-platform contracts. Replacing HLNA's Tauri shell wholesale is not justified by the current evidence. Reuse interaction patterns and isolated React components only after dependency and IPC boundaries are mapped; do not port either entire frontend shell.

HLNA's current interface is a small custom Tauri/TypeScript surface, not a mature component framework. The future agentic interface should be based on a selected upstream component library or carefully isolated upstream components, rather than a hand-built collection of one-off panels. Preserve the separate Desktop and Helena Overlay surfaces.

## 12. Updated subsystem-level reuse decision

| Subsystem | Best source / decision | Direct code adoption status |
|---|---|---|
| Skill package format and progressive loading | Hermes Agent Skills-compatible `SKILL.md` + support directories; Row-Bot progressive activation patterns | **Adopt the format/pattern**; inspect minimal loader code before vendoring |
| Skill curation and lifecycle | Hermes Curator usage tracking, stale/archive, reversible review | **Adopt design**; direct code still coupled to Hermes config/CLI |
| Adaptive learning from corrections | Row-Bot Learning proposal/evaluation/review/undo flow | **Priority donor for staged extraction**; not a drop-in package |
| Personal model fine-tuning | Row-Bot optional training engine | **Reject for this hardware class**; 16 GB train / 8 GB run GPU requirement |
| Tool discovery/search | Row-Bot `capability_search.py` | **First concrete direct-vendoring candidate**; stdlib-only, Apache-2.0 |
| Full dynamic tool bridge | Row-Bot `tools/discovery.py` | Reuse architecture only until LangChain/Pydantic and policy coupling are proven acceptable |
| Long-term memory | Hermes bounded memory as low-cost baseline; Row-Bot provenance and graph concepts as optional later layers | Do not import Row-Bot graph stack into baseline |
| Agentic UI | Reuse Hermes/Row-Bot interaction patterns; keep HLNA Tauri host until a whole-app proof wins | No whole-shell transplant approved |
| Task orchestration | Row-Bot durable task/agent orchestrator is a strong reference; inspect isolated module closure and runtime coupling next | Not a drop-in yet |

### Next source-adoption work

1. Trace the exact Row-Bot Learning package dependency closure, separating the lightweight capture/store/redaction/proposal layer from agent/evaluation/sandbox/training integration.
2. Inspect Hermes' skill create/manage and curator review execution path, including which model calls it makes and whether it executes skill scripts.
3. Audit the standalone Row-Bot capability search module and its tests for direct vendoring; if imported, preserve its Apache-2.0 license and upstream commit/path provenance.
4. Compare the minimal task/mission state machines and approval activity models from Row-Bot against Hermes Desktop's task UI, without importing a whole shell.
5. Produce a subsystem-by-subsystem adopt/vendor/adapt/reject map and a staged migration plan. Only then begin the first source import batch.


## 13. Additional cost and safety checks

### Hermes Curator cost and defaults

The pinned `agent/curator.py` sets:
- 7-day default interval and 2-hour minimum idle period.
- Deterministic stale/archive transitions (14/30 days) with no model call.
- LLM consolidation disabled by default (`DEFAULT_CONSOLIDATE = False`).
- Curator archives rather than deleting, and pinned/cron-referenced skills are protected.

The pinned Curator documentation says a full LLM consolidation sweep typically takes **50–100 API calls**. That makes the LLM curator unsuitable as a frequent background task on a budget-constrained setup. HLNA should start with deterministic usage tracking, duplicate detection and recoverable archive; any model-driven consolidation should be explicit, user-triggered or very infrequent, use the selected local model when available, have a strict call budget and show a preview before applying changes.

The Hermes skill-manager source also shows that foreground security scanning of agent-created skills is configuration-gated (`skills.guard_agent_created`, default false in the inspected implementation), while the background-review path is stricter. Therefore we must not assume every Hermes-created or installed skill has passed a mandatory scan. HLNA must enforce its own review/provenance boundary, and skill instructions must never grant execution permissions.

Pinned references:
- [Curator implementation](https://github.com/NousResearch/hermes-agent/blob/a6d60eda2aa6d0bf59189a79647ca8e35600a141/agent/curator.py)
- [Skill manager implementation](https://github.com/NousResearch/hermes-agent/blob/a6d60eda2aa6d0bf59189a79647ca8e35600a141/tools/skill_manager_tool.py)
- [Curator documentation and call-cost note](https://github.com/NousResearch/hermes-agent/blob/a6d60eda2aa6d0bf59189a79647ca8e35600a141/website/docs/user-guide/features/curator.md)

### First direct code reuse is now in progress

The standalone Row-Bot capability-search module identified in §11.3 has now been vendored into a separate HLNA feature branch:
- [PR #10 — lightweight capability search](https://github.com/joedanielmsn/Assistant_v2/pull/10)
- Exact source revision and Apache-2.0 license are retained in the branch.
- The HLNA Skills panel can search local skill metadata through a strict IPC command.
- Search does not enable or execute skills and does not change tool permissions.
- CI is running; do not treat this as merged or released until all checks pass and the PR is reviewed.

This is the intended reuse-first workflow: take a small, proven upstream component with a clean dependency boundary, preserve its licence/provenance, and integrate it into HLNA instead of rewriting the same algorithm.


### 13.1 Learning package coupling: additional import-path evidence

A focused import review of the pinned Row-Bot Learning tree found **79 Python modules** under `src/row_bot/learning/`, before counting the surrounding agent, evolution, task and provider modules it calls into. This is not a 79-module eager import closure; it is the size of the Learning source subsystem.

Representative coupling:
- `capture.py` depends on the Learning contracts, redaction, picture handling and SQLite/blob store; it also has a LangChain message conversion path.
- `changes.py` depends on Row-Bot's evolution proposal system, hidden evaluation and skill/behaviour release application.
- `evaluation.py` depends on hidden task packs, the real runtime, audit vault, spending meter and the sandbox.
- `sandbox.py` owns child-process execution, network/process guards and platform-specific limits.
- `store.py` depends on Row-Bot data paths, contracts and sealing; it is not an independent database module.
- `runner.py` connects Learning to the personal-model training supervisor, even though personal-model training can be disabled.

The feature therefore cannot be honestly described as a lightweight, drop-in learning library. A safe extraction needs a module-by-module dependency map and tests against HLNA's existing conversation, broker and storage contracts. The likely first reusable slice is the data/proposal/evaluation *design*, with carefully chosen source modules vendored only where their dependencies are genuinely separable. Do not transplant the 79-file subsystem wholesale.

### 13.2 Revised adaptive-learning extraction order

1. Reuse Row-Bot's learning record contracts, provenance/lineage model and redaction concepts only after verifying which modules can be isolated from Row-Bot's data paths and secrets.
2. Reuse its correction-signal taxonomy (Teach, retry, stop, failure, denied action) but only capture explicitly opted-in HLNA activity.
3. Reuse the lesson/way-of-working/skill proposal lifecycle and user review/undo UX.
4. Reuse the held-out evaluation approach, but initially evaluate static declarative changes with bounded local test cases; do not execute generated scripts as part of learning.
5. Defer its process sandbox, practice-task generation, experimental strategy comparisons, external Hugging Face workflow and personal-model training until each has an independent need, resource budget and OS-isolation proof.

This preserves the most valuable adaptive behaviour without adopting the expensive and deeply integrated training/evaluation infrastructure before it is justified.



## 14. HLNA-owned interface — explicit product boundary

The user has explicitly chosen to design and implement HLNA's interface ourselves because the UI is a major part of the product and needs room for substantial HLNA-specific experiences.

### Decision

**Do not adopt assistant-ui or another assistant-specific UI framework as HLNA's primary interface.** Do not transplant Hermes Desktop's renderer or component tree. The assistant-ui source inspection remains useful as research into interaction patterns and accessibility, but it is not an approved dependency or implementation direction.

HLNA owns:
- visual language, layout system, navigation and window composition;
- chat and conversation experience, including streaming, message rendering and composer behaviour;
- Helena Overlay and its distinct interaction model;
- agent/task activity, plans, tool traces, approval prompts and recovery surfaces;
- skill discovery, installation/review, configuration and lifecycle screens;
- memory, learning, automation, model/resource profile and permission controls;
- motion, animation, accessibility and responsive behaviour across HLNA surfaces.

### What may still be reused

The custom UI does not mean rebuilding backend infrastructure. Keep evaluating mature non-UI libraries and engines for agent execution, tool protocols, skill metadata/loading, memory retrieval, scheduling and safe task orchestration. UI-independent protocols, schemas and accessibility guidance may inform HLNA's implementation, but no external assistant UI package is required.

A general-purpose visual primitive may be considered only if it does not dictate HLNA's product structure or visual identity and offers a clear maintenance/accessibility advantage. Any such dependency requires a separate, explicit proof-of-fit; it must not silently grow into a UI-framework adoption.

### Implementation boundary

Keep Tauri as the native host and retain the existing backend/SQLite authority. Build the interface as HLNA-owned TypeScript components and state flows. The current renderer is imperative TypeScript; do not preselect a React migration or wholesale rewrite merely to match another assistant. Choose any framework change only if HLNA's own requirements justify it. Reuse existing HLNA IPC and host-enforced broker policy.

The interface must render authoritative backend state rather than invent agent progress. Approvals are requested and enforced by the host/broker; UI controls are not security boundaries.

### Acceptance criteria

1. HLNA's visual identity and interaction model remain fully controlled by HLNA.
2. Chat streaming, history, cancellation, error handling and overlay behaviour continue to use existing host-owned state and IPC.
3. New agentic surfaces can be added without importing another assistant's navigation, session model or design system.
4. Tool activity and approval state are sourced from typed backend events; UI presentation never grants capabilities.
5. UI responsiveness, startup and packaged memory use are measured on the target Windows laptop.
6. External UI packages are optional, narrowly scoped primitives only; no assistant-specific UI runtime is adopted by default.

### Research disposition

The pinned assistant-ui inspection is retained as a reference only:
- Repository: https://github.com/assistant-ui/assistant-ui
- Inspected revision: 48afd2edc1a0dbb63996755a48ebd26fa8fb1614
- Its composable runtime, streaming and approval patterns may inform design research, but its package is **not approved for adoption**.

This is a product boundary, not a temporary technical limitation: HLNA's interface is a first-party differentiator and will be built as HLNA.


## 15. Pinned source comparison — skills, memory and learning boundaries

This comparison uses the pinned donor revisions, not moving default branches:
- Row-Bot: `siddsachar/row-bot` at `29f38e47f76e41ba86e866b5d91454f4fd4899c1`.
- Hermes: `NousResearch/hermes-agent` at `a6d60eda2aa6d0bf59189a79647ca8e35600a141`.

### Skill packaging and progressive disclosure

**Hermes source findings**
- `tools/skills_tool.py` defines the skill package as a directory with `SKILL.md` (YAML frontmatter plus instructions) and optional `references/`, `templates/`, `assets/`, and `scripts/`.
- Discovery/listing returns name and description metadata; a separate view operation returns the full skill content and linked files. This is the important token-saving boundary: catalog discovery does not inject every skill body.
- The catalog uses a bounded per-session discovery cache with a short TTL and directory signatures.
- `hermes_cli/skills_hub.py` preserves source/trust distinctions (built-in, trusted, community, local) and source metadata for discovery/install surfaces.

**Row-Bot source findings**
- `src/row_bot/skills.py` uses `SKILL.md` packages with YAML frontmatter, bundled read-only skills and user-writable skills; user skills can override bundled skills with the same name.
- Its pinned architecture describes progressive skill search/load, metadata-only search, exact canonical skill activation, strict skill-root path confinement for linked files, per-task activation persistence, and a cap on automatically selected skills.
- Row-Bot's broader Skills Hub adds source adapters, import detection, installation, provenance and catalog indexing. That is a substantially larger subsystem than HLNA needs for its first user-managed skill library.

**HLNA disposition**
- Reuse the open skill-package convention and progressive-disclosure contract rather than inventing a proprietary format.
- Do not copy the entire Hermes or Row-Bot Skills Hub. Start with metadata-only catalog/search, explicit user enablement, one-skill-at-a-time instruction loading, optional read-only references, provenance, versioning and path confinement.
- Treat executable scripts as a separate future capability requiring review, explicit permissions and OS-level isolation. A skill document must never grant tools or permissions by declaring them in its own text.
- Keep skill discovery and activation separate: search must not install, enable or execute anything.
- Before importing parser/installer code, calculate its exact dependency closure. Row-Bot's current skill parser imports YAML; this is not a zero-dependency drop-in for HLNA's current Python standard-library discovery slice.

### Memory and adaptation

**Hermes source findings**
- `agent/memory_manager.py` is a provider fan-out/adapter layer around a defined `MemoryProvider` contract. It includes bounded external-provider prefetch, timeouts, stuck-call admission controls, caller scoping and context sanitization. It is not a self-contained memory database module.
- This is a useful architectural pattern: separate the memory contract from storage providers, and keep external provider calls bounded and optional.

**Row-Bot source findings**
- The pinned architecture describes a richer knowledge graph and bounded recall pipeline: local SQLite entities/relations, lexical and semantic candidate retrieval, optional FAISS vectors, graph expansion, confidence/evidence/recency scoring, and context-budgeted injection.
- It also describes automatic background extraction and a periodic dream/refinement cycle. These capabilities can be valuable, but the graph/vector stack and background model calls add storage, dependency, compute and maintenance costs; they should not be made mandatory in HLNA's default laptop profile.
- The existing HLNA SQLite store is a suitable initial durable authority. Do not introduce a second mandatory graph database or embedding model before a measured need is demonstrated.

**HLNA disposition**
- Adopt a small provider interface and bounded recall policy as design patterns, not wholesale memory subsystem imports.
- Begin with local structured facts/preferences/workflow outcomes in the existing SQLite store; attach provenance, confidence, timestamps and user correction state.
- Retrieve only relevant records under a strict context budget. Keep semantic embeddings optional and lazily available; lexical/local retrieval must continue to work without downloading a model.
- Make background consolidation event-driven and low-priority, with pause/disable controls. No always-running model-based dream cycle in the default profile.
- Learning should first mean user-approved adaptation: capture explicit corrections, confirmed preferences and successful reusable workflows; propose a skill/update for review rather than silently rewriting its own instructions or changing permissions.
- Keep raw conversation retention, memory extraction and skill creation as distinct user-controllable policies.

### Source adoption conclusion

| Capability | Reuse decision | Reason |
|---|---|---|
| Skill package convention | Adapt | Both pinned projects use a simple `SKILL.md` package with metadata and instructions. |
| Progressive disclosure | Adopt the pattern; adapt implementation | Clear metadata/search versus full instruction loading boundary; low prompt overhead. |
| Skill Hub / remote marketplace | Defer | Larger trust, provenance, dependency and install surface; not needed for first local library. |
| Hermes memory provider contract | Adapt the interface pattern | Useful separation and bounded calls, but manager is coupled to Hermes internals. |
| Row-Bot knowledge graph + FAISS | Defer optional components | More powerful recall, but not justified as mandatory baseline on target hardware. |
| Autonomous self-modifying learning | Do not enable by default | User-approved corrections and reviewed proposals are safer, more predictable and cheaper. |

This is a source-level direction, not a claim that the listed subsystems have been imported. No skill package parser, memory provider, graph store, embedding model or autonomous learning loop is added by this research update.


## 16. Pinned source comparison — agent execution, budgets and user-approved adaptation

This section is based on the pinned Row-Bot architecture document and pinned Hermes source files:
- Row-Bot `docs/ARCHITECTURE.md`, commit `29f38e47f76e41ba86e866b5d91454f4fd4899c1`.
- Hermes `agent/conversation_loop.py`, `agent/memory_provider.py`, `agent/memory_manager.py`, and `tools/registry.py`, commit `a6d60eda2aa6d0bf59189a79647ca8e35600a141`.

### Agent loop and tool execution

**Hermes**
- The pinned runtime has a substantial integrated agent loop. The conversation loop, turn phases, tool execution, provider handling, prompt/context management and persistence are coordinated across a large set of internal modules.
- Its memory and tool abstractions depend on Hermes-specific context, registry, configuration, provider and session contracts. These are not drop-in libraries merely because individual files are modular.
- Importing the loop would mean adopting a large portion of Hermes' runtime assumptions and dependency graph, not just copying a small agent loop.

**Row-Bot**
- Its documented runtime is built around LangGraph, a ReAct agent, explicit context preparation, provider-aware model readiness, cancellation, checkpointing and progressive capability discovery.
- The most useful reusable ideas are product-level contracts: a single authoritative parent turn, explicit turn budgets, deterministic tool discovery, exact-name invocation, cancellation propagation, and checkpoint-safe recovery.
- Durable parent/child orchestration is a major subsystem with a task database, leases, inboxes, event ordering, checkpoint snapshots, retries and concurrency queues. It is not a lightweight dependency to import independently.

**HLNA disposition**
- Do not replace the current working HLNA tool loop with either complete runtime at this stage.
- Treat Hermes' loop as a reference implementation and Row-Bot's explicit budgets/recovery contracts as a design donor.
- Continue with one primary agent and bounded sequential tool execution by default. Multi-agent delegation remains an optional later layer, not a baseline requirement.
- Any future runtime adoption must prove compatibility with HLNA's Tauri/Rust host, Python sidecar, Ollama loopback, typed IPC, host-owned permissions, streaming and cancellation before migration is considered.

### Budgets, concurrency and recovery

Row-Bot documents several particularly valuable mechanisms:
- A per-logical-turn model-iteration budget with durable usage accounting.
- A single tool-free finalization pass when the budget is exhausted.
- Repeated identical tool-call detection using a process-keyed HMAC digest rather than storing raw arguments for loop detection.
- FIFO admission against both per-parent and global child concurrency limits.
- Snapshot semantics so changing settings affects new runs, not active or interrupted runs.
- Cancellation and explicit recovery that do not blindly replay abandoned tool calls.

These mechanisms are strong design references, but their full implementation depends on Row-Bot's LangGraph checkpoints, agent-run store and orchestrator. **Do not copy the orchestration subsystem wholesale.** First map the minimum budget, no-progress, cancellation and durable task-state requirements onto HLNA's existing generation and SQLite contracts.

### Adaptive learning and controlled evolution

Row-Bot's pinned `Controlled Self-Evolution` design is explicitly proposal-driven rather than an unrestricted code-rewrite loop:
- insights and repeated workflows can produce reviewable proposals;
- proposals have durable states such as draft, ready, approved, applied, verified, rejected and failed;
- supported proposal types include skill creation/patching, skill consolidation, settings changes and memory corrections;
- skill mutations are bounded, backed up and approval-gated;
- rejected proposals are remembered to avoid repeatedly presenting the same rejected change.

This is a close conceptual match for the user's desired adaptive assistant, but the complete engine is tied to Row-Bot's insights, skill library, settings, status tools and persistence.

**HLNA disposition**
- Adopt the proposal lifecycle as a design pattern; do not import `evolution.py` wholesale.
- HLNA learning should first capture explicit corrections, confirmed preferences and successful workflows, then offer reviewable memory or skill proposals.
- Applying a proposal must be an explicit user action with a visible diff/preview, provenance, audit history and rollback where mutation is supported.
- Never let a skill, memory or model-generated suggestion silently grant tools, permissions, network access or filesystem scope.
- Keep autonomous self-modification and unattended code changes out of the default product.

### Resource-aware memory refinement

Row-Bot's knowledge graph combines SQLite entities/relations, lexical search, optional FAISS embeddings, graph expansion, confidence/evidence/recency scoring, and a five-phase Dream Cycle. The Dream Cycle runs only in a configured idle window, checks that the app is idle, records a journal, and can be disabled or manually triggered. Its graph/vector and model-based refinement are useful advanced capabilities, but they add background model calls and extra storage/indexing.

**HLNA disposition**
- Start with SQLite-backed structured memory and deterministic lexical retrieval.
- Keep vector embeddings and graph expansion optional and lazy; do not require a separate embedding model for core memory.
- Make consolidation event-driven and explicitly idle-aware, with a user-visible pause/disable setting and bounded work per cycle.
- Prefer reviewable proposed merges/corrections over silent memory rewrites.
- Measure idle CPU/RAM and model residency before enabling any background refinement by default.

### Source adoption matrix update

| Subsystem | Decision | What HLNA takes |
|---|---|---|
| Hermes agent loop | Reference only | Patterns and failure cases; no runtime import now |
| Row-Bot LangGraph agent runtime | Defer | Explicit contracts inform design; current HLNA loop remains until a proof-of-fit warrants replacement |
| Row-Bot turn budgets/no-progress guards | Adapt selectively | Bounded iterations, deterministic loop detection, exactly-once finalization concepts |
| Row-Bot durable multi-agent orchestrator | Defer | Optional future capability; too coupled and substantial for default laptop runtime |
| Row-Bot controlled evolution | Adapt pattern | User-approved proposals, preview, audit, rollback and rejection memory |
| Row-Bot graph + Dream Cycle | Defer optional | Keep lexical SQLite memory baseline; add graph/vector refinement only when measured useful |

No agent runtime, LangGraph dependency, child-agent orchestrator, controlled-evolution engine, vector database, or background Dream Cycle is imported by this research update.


## 17. Skill-engine implementation proof-of-fit — Row-Bot parser versus HLNA runtime

### Pinned Row-Bot implementation inspected

Source: `siddsachar/row-bot/src/row_bot/skills.py` at `29f38e47f76e41ba86e866b5d91454f4fd4899c1`.

The module provides more than a Markdown parser:
- `Skill` data model with identity, display metadata, description, instruction body, linked tool names, version, tags, activation hints, author, source, path and enablement state.
- YAML frontmatter parsed with `yaml.safe_load`; malformed/missing metadata and empty instruction bodies are rejected.
- Bundled read-only and user-writable skill roots, with user skills overriding bundled names.
- Persisted enable/disable and pin state, with migration behaviour and default rules.
- Tool guides linked to active tools, on-demand workflows, prompt assembly and a cache that notices user-folder changes.
- Activation checks can consult source provenance and reject blocked skills.

### Dependency and runtime compatibility

The Row-Bot parser imports PyYAML at module import time. Row-Bot's pinned `pyproject.toml` declares `pyyaml>=6.0,<7.0` among its broad application dependencies; the skill module itself does not isolate YAML as an optional extra.

This is not a clean drop-in for HLNA's current Python sidecar:
- HLNA intentionally starts embedded CPython with isolated flags (`-I -S -B`) and a restricted module path.
- That runtime is designed around the standard library and explicitly avoids ambient site-packages/pip imports.
- Adding PyYAML to the global interpreter or enabling site-packages would weaken the current runtime boundary and would not be a justified one-line dependency change.
- Importing the complete Row-Bot skills module would also pull Row-Bot application paths, configuration, provenance, registry and runtime assumptions—not merely the parser.

The reusable capability is therefore the **package contract and lifecycle semantics**, not the complete module.

The inspected parser also reads each discovered `SKILL.md` fully before parsing, and the shown parser/discovery path does not impose explicit per-file byte, total-skill-count or aggregate instruction-token limits. HLNA should add these limits regardless of which parser is selected. YAML safe-loading is preferable to unsafe object construction, but it does not replace input-size limits, schema validation, path confinement or review of untrusted instruction content.


### HLNA existing implementation comparison

The current HLNA skill catalog is intentionally much smaller:
- metadata and instructions are defined as typed in-code records;
- catalog listing returns metadata without exposing prompt text;
- search uses the already-adopted provider-neutral local lexical search;
- explicit skill IDs are resolved by the host and unknown IDs fail closed;
- skill tool IDs are checked against a host-owned allowlist;
- only the Calculation skill currently exists.

This is a safe first-party baseline but not yet a user-installable, file-backed skill library. It lacks the full package lifecycle: discovery from directories, frontmatter parsing, provenance, version/update state, user enablement and reviewable installation.

### Decision

**Adopt the SKILL.md package convention and progressive-disclosure lifecycle; do not import Row-Bot's entire skills.py module.** Do not add PyYAML or relax the isolated Python runtime merely to parse frontmatter.

Before implementing file-backed skills, compare two narrow parser options:
1. A Rust-host parser using a maintained YAML implementation, returning a strictly validated, typed skill manifest over existing IPC.
2. A small, deliberately restricted frontmatter format/parser that remains standard-library-only, if compatibility with the broader SKILL.md ecosystem can be preserved without accepting ambiguous YAML.

Do not silently write a home-grown general YAML parser. If a restricted subset is selected, document the supported syntax, reject unsupported constructs and test malformed/oversized inputs.

### Required skill package contract

A future HLNA package should separate descriptive metadata from executable capability:
- Required metadata: stable ID, display name, description, version, author/source and compatibility declaration.
- Instruction body: untrusted guidance text; it cannot grant tool IDs, permissions or filesystem/network access.
- Optional references/templates/assets: loaded only on explicit need and confined to the canonical package root after resolving symlinks.
- Optional scripts: disabled by default and not run in-process; require separate review, explicit user enablement, host-mediated permissions and OS-level isolation.
- Tool access: granted only by HLNA's host/broker allowlist and current user policy, never by a manifest's `tools` field alone.
- Provenance: source URI/registry, publisher identity where available, exact revision/hash, licence, install date and trust/review status.
- Lifecycle: discover metadata → inspect full instructions/files → install/review → enable → activate for a task → disable/uninstall; each stage is explicit and auditable.
- Runtime: metadata-only search; load only selected instructions and references; hard limits on file count, byte size, recursion and prompt tokens.

### Migration plan

1. Keep the current in-code Calculation skill working.
2. Define a versioned neutral skill manifest and package contract in docs/tests before parser implementation.
3. Prototype parser alternatives in isolation; do not weaken the Python sidecar flags.
4. Add directory discovery and metadata-only search behind a feature flag, without auto-enabling third-party packages.
5. Add explicit review/enable controls and provenance before any external skill installation.
6. Add references/assets with canonical path confinement and size limits.
7. Consider scripts only after a separately reviewed isolation design.

No parser, YAML dependency, marketplace, external skill installer or executable-skill support is imported by this research update.


## 18. Controlled evolution — implementation and test proof-of-fit

The Row-Bot proposal-driven learning direction was checked against its pinned implementation tests, not just the architecture overview:
- Source test: `tests/subsystem/dream_cycle/test_controlled_self_evolution.py` at `29f38e47f76e41ba86e866b5d91454f4fd4899c1`.
- The tests cover durable proposal creation and status transitions; mapping insight categories to proposal types; investigation drafts; duplicate prevention after terminal actions; rejecting obsolete/unsafe skill proposals; and preventing system-maintenance observations from becoming user workflow skills.
- A skill proposal test verifies the skill is absent before the proposal is applied and present after an explicitly approved apply action.
- Tests also cover recording an action run with `approved_by_user` and a successful result, plus rejecting or preserving proposals that are review-only and cannot actually be applied.

### HLNA adoption boundary

This supports adopting the **proposal lifecycle** as a product pattern, not copying the implementation. Row-Bot's engine depends on its own insight store, thread store, skills engine, data paths, tool schemas and runtime status tooling.

For HLNA, the first learning release should remain narrow:
1. Record an explicit correction or confirmed preference with provenance.
2. Detect a repeated workflow only when evidence is strong enough; do not infer a durable preference from a single request.
3. Create a reviewable proposal containing rationale, source evidence, confidence, exact proposed change and verification criteria.
4. Show a human-readable diff/preview before any write.
5. Apply only after a direct user approval, recording actor, time, prior value and new value.
6. Verify the result; retain rejected/applied history and provide rollback for supported mutations.
7. Keep skill proposals disabled until file-backed skill packages, trust/provenance and tool-authority separation are implemented.

This makes adaptation useful without an unrestricted self-editing agent. It also gives HLNA a concrete acceptance test: **a proposal can be generated without changing memory, settings or skills; only an approved, validated action may mutate them.**


## 19. External standards and a low-dependency memory retrieval baseline

### Agent Skills format

The current Agent Skills specification confirms the package convention already observed in Hermes and Row-Bot:
- a directory with a required `SKILL.md`;
- YAML frontmatter requiring `name` and `description`;
- Markdown instruction body;
- optional `scripts/`, `references/` and `assets/`;
- metadata-first progressive disclosure, with the complete instructions loaded only when a skill is activated and supporting resources loaded only when needed.

Primary specification: https://agentskills.io/specification

**HLNA decision:** target compatibility with the standard package shape, but apply stricter HLNA policy than the format itself. The specification's optional `allowed-tools` field is described as experimental and implementation-dependent; HLNA must not treat it as a permission grant. The host's allowlist and broker remain authoritative. Skill scripts remain non-executable by default.

### Memory retrieval baseline: SQLite FTS5

SQLite's official FTS5 module provides local full-text indexing, phrase/prefix queries and relevance ordering without a separate vector database or embedding model. FTS5 is part of the SQLite amalgamation, but builds can vary; HLNA must feature-detect actual runtime support rather than assume it.

Primary documentation: https://www.sqlite.org/fts5.html

**HLNA decision:** before introducing embeddings, evaluate FTS5 against the current SQLite store for local structured memory and skill/reference metadata. If available, use it as an optional index over records already owned by SQLite; retain a deterministic lexical fallback when FTS5 is unavailable. Do not duplicate source records in a separate search database.

A first implementation should index only approved memory records and metadata, not indiscriminately index every raw conversation. Retrieval should filter by provenance, confidence, recency and user-approved status, then enforce a strict context budget. Search ranking is a retrieval aid, not permission to inject sensitive or unapproved records.

### Verification still required

- Confirm whether the exact SQLite library bundled with HLNA's embedded Python has FTS5 enabled on Windows.
- Benchmark index size, insert/update cost and query latency with representative local data.
- Verify migrations, backup/restore, deletion propagation and fallback behaviour.
- Do not add FTS5 virtual tables to production schema until the runtime probe and migration tests pass.


## 20. HLNA SQLite memory proof-of-fit — current implementation versus planned design

### What exists in source today

The current `src/hlna/storage/conversations.py` is a deliberately narrow `SQLiteConversationStore`:
- One SQLite connection protected by an `RLock`, with foreign keys, WAL and FULL synchronous mode.
- Durable `conversations` and `messages` tables, a foreign-key cascade, chronological sequence and activity indexes.
- Transactional message append with `BEGIN IMMEDIATE`, rollback on failure and monotonic activity timestamps.
- Plain-text chat history only; the module explicitly excludes credentials, raw tool arguments, attachments and model-generated execution instructions.
- No memory-fact table, memory provider interface, FTS5 virtual table, embedding index, or skill package store exists in this module today.

The existing schema is a useful canonical SQLite foundation, but **conversation history is not yet a user-memory system**. The architecture document's broader memory design remains a proposal, not implemented functionality.

### FTS5 integration fit

The store already uses Python's standard-library `sqlite3` connection. FTS5 can therefore be evaluated without adding a Python package or a second database, provided the exact SQLite library bundled with the embedded CPython build includes FTS5.

Recommended validation is a runtime capability probe that attempts to create and drop a temporary FTS5 virtual table inside a disposable in-memory connection. Do not rely only on `sqlite_compileoption_used('ENABLE_FTS5')`: compile-option reporting can be incomplete for builds where FTS5 is enabled through a bundled extension/build configuration. The actual virtual-table creation is the decisive test.

If supported, FTS5 can index a dedicated memory-record table in the same database. It should not index raw conversation messages by default.

### Proposed memory-record boundary (design only)

Keep one canonical record table and one derived search index:
- `memory_records`: stable ID, category, statement/value, normalized searchable text, project scope, provenance/source reference, confidence, confirmation state, created/updated/expiry timestamps, and lifecycle status.
- FTS5 index: only the approved/searchable projection of active records; never store credentials or unrestricted raw conversation text in the index.
- Optional later `memory_evidence`: links a record to one or more message/task/document references without duplicating their contents.
- FTS5 triggers or transactionally maintained index updates must keep insert/update/delete in sync. Deletion and expiry must remove the search entry in the same transaction.
- Query results must be filtered by category, project scope, active status, confirmation/trust state and retention policy before any prompt projection is constructed.
- Enforce a small result count and token/character budget; ranking must not override policy or user intent.

Do not put all user/project/task memory into one untyped text blob. Keep categories and provenance queryable, and distinguish user-confirmed facts from model-suggested candidates.

### If FTS5 is unavailable

Keep the same canonical records and API. Fall back to deterministic bounded lexical matching over pre-normalized terms/metadata, or the already adopted provider-neutral capability-search primitive for metadata-only catalogs. Do not install a separate search service or embedding model merely to compensate for a missing FTS5 module.

### Migration and measurement gates

Before production adoption:
1. Probe FTS5 in the exact packaged Windows CPython runtime, not only the developer's system Python.
2. Verify the probe does not modify the user's real database.
3. Add a versioned, transactional schema migration and backup/restore coverage.
4. Test insert/update/delete/expiry consistency between canonical rows and FTS index.
5. Test Unicode, punctuation, short queries, phrase/prefix matching, and false-positive behavior.
6. Benchmark query latency, write/update cost, index size and idle CPU with representative data.
7. Confirm that deleting a memory record also removes it from every derived index/cache covered by the retention contract.
8. Keep a deterministic fallback and test it independently.

**Decision:** FTS5 remains the preferred first experiment because it can share the existing SQLite runtime and does not require another model or database. It is not approved for production schema yet. The current conversation store remains unchanged until the packaged-runtime probe and migration tests pass.


## 21. Rust Agent Skills parser candidate — pinned source review

### Candidate inspected

- Project: `aussierobots/turul-agent-skills`
- Crate: `turul-agent-skills` v0.1.4
- Inspected source revision: `104bc8d5c5d1540a221e010b4c77e7609311d41a` (16 November 2026)
- Repository declares MIT OR Apache-2.0; the crate has no runtime, network or LLM dependency according to its documentation.
- Runtime dependencies in the pinned manifest: `unicode-normalization`, `unicode-properties`, `saphyr-parser`, and `thiserror`. It does not depend on Serde/YAML Serde, PyYAML, Tokio, or a model SDK.
- Workspace MSRV: Rust 1.94. This must be checked against HLNA's pinned CI/build toolchain before adoption.

### What it does well

- Implements the Agent Skills `SKILL.md` format in Rust, with a custom restricted YAML-frontmatter parser over `saphyr-parser`.
- Enforces a strict schema for standard fields while preserving runtime-specific extension fields for lenient loading.
- Explicitly rejects YAML anchors, tags, aliases, flow collections and multiple documents; nesting depth is capped at 64.
- Has bounded directory discovery: depth 6 and at most 2,000 directories per scope; skips `.git` and `node_modules`.
- Directory discovery checks canonical paths and refuses to follow directory symlinks that resolve outside the configured scope.
- Provides strict validation and lenient loading separately, structured diagnostics, deterministic name collision handling, metadata catalog rendering, and progressive activation.
- Bundled file listing is sorted and lists symlinks without following them; activation only lists resource names and does not open or execute scripts.
- The project reports conformance fixtures ported from the `skills-ref` reference implementation and documents known divergences.

### Gaps and security caveats found in source

- The inspected `read_and_parse` path uses `fs::read_to_string` without a maximum `SKILL.md` byte size. The directory scan is bounded by directory count/depth, but individual files and aggregate skill count/bytes are not fully bounded by those limits.
- `find_skill_md` checks whether the candidate file exists and then reads it; the normal file read follows a symlink. The discovery walk's outside-root directory-symlink check does not by itself prove that a `SKILL.md` file symlink is contained.
- Bundled-file enumeration is intentionally recursive and uncapped; the separate activation presentation caps the number of resource names, but callers of the full listing API still need their own limits.
- The library does not enforce HLNA's permissions. Its `allowed-tools` field is an experimental format field and must be treated as descriptive/untrusted metadata, never as an authorization grant.
- The repository is very new (created 6 November 2026, last pushed 16 November at the inspected revision) and has very low public adoption. The code is promising but not yet a proven mature dependency.
- The project has dual MIT/Apache licensing, but the precise crate package and transitive licence closure still need the normal licence audit.

### Comparison against other parser candidates

| Candidate | Strength | Blocking concern | Current disposition |
|---|---|---|---|
| Row-Bot `skills.py` | Proven package lifecycle and parser semantics | Python/PyYAML import conflicts with isolated `-I -S` sidecar; coupled to Row-Bot | Reuse format/patterns only |
| Govcraft `agent-skills` 0.4.0 | Typed API, spec validation, small API surface | Depends on `serde_yml 0.0.12`; directory loader reads unbounded files and does not establish path containment | Do not adopt as-is |
| Cersei `cersei-skills` 0.2.6 | Skill registry/parser and typed metadata | Depends on deprecated `serde_yaml 0.9`, broader dependencies and Cersei SDK contracts | Reject for HLNA baseline |
| Aussie Robots `turul-agent-skills` 0.1.4 | Small Rust-only runtime closure, bounded discovery, custom restricted parser, symlink-aware directory traversal | Very new; no per-file byte cap; skill-file symlink handling needs a wrapper/fix; Rust 1.94 MSRV | Best current prototype candidate, not yet approved |
| Direct `serde-saphyr` | Maintained Serde YAML parser with configurable parsing budgets | Larger general-purpose YAML surface and dependency closure; still needs HLNA-specific frontmatter/path/lifecycle logic | Keep as alternative if custom subset proves incompatible |

### Recommended proof-of-fit

The next practical parser prototype should evaluate `turul-agent-skills` behind an HLNA-owned wrapper, without granting it control over the skill roots or execution policy:
1. Confirm Rust 1.94 compatibility with the actual CI and packaged Windows toolchain.
2. Add an HLNA file-size cap before handing bytes to the parser; cap total discovered skills and total metadata bytes in addition to directory count/depth.
3. Resolve and verify every `SKILL.md` and referenced file against the canonical package root, reject symlink escapes (including a symlinked `SKILL.md`), and avoid time-of-check/time-of-use path races where practical.
4. Disable all script execution and treat every listed `allowed-tools` value as inert metadata.
5. Compare its parser behavior against the Agent Skills specification and upstream fixtures, especially YAML scalar typing, multiline descriptions, duplicate keys, Unicode names, unknown extension fields and Windows paths.
6. Build a minimal integration test that returns typed skill metadata to the existing Python sidecar through the established host boundary; do not let the UI or parser invoke tools.
7. Measure build/dependency size and runtime parse/discovery cost with a representative skill set.

**Decision:** `turul-agent-skills` is now the leading small-parser prototype candidate, not an approved dependency. The parser should remain a host-side metadata reader; HLNA owns install/review/enable state, provenance, capability authorization, instruction loading policy, and all execution.


## 22. Skill parser integration boundary in the current Tauri/Python architecture

The current source confirms:
- `desktop/app` is the Tauri v2 host crate; it owns window lifecycle and routes WebView requests through `host_request`.
- `desktop/host` is a small Rust process bridge crate; it owns sidecar process startup, fixed interpreter arguments, bounded JSONL frames and request/response matching.
- The Python sidecar is launched with `-I -S -B`, deliberately excluding ambient site-packages.
- `desktop/app/Cargo.toml` currently has only Tauri, Serde and Serde JSON as direct application dependencies; the host bridge crate itself currently depends on Serde JSON only.

### Integration consequence

A Rust skill parser should not be added to the Python sidecar by enabling site-packages or adding PyYAML. That would undo the existing isolation decision and introduce a second dependency-management path into the embedded runtime.

If the Rust parser candidate passes proof-of-fit, the cleanest architecture is a small host-side domain crate (or a tightly scoped module in the Tauri host initially) that:
1. Accepts only host-configured skill roots; WebView input cannot choose arbitrary roots.
2. Performs bounded discovery, canonical path validation and file-size checks before parsing.
3. Returns typed metadata and diagnostics for the Skills UI; it never grants tools or executes scripts.
4. Loads selected instruction/reference text only after a separate activation request, still under host path and size limits.
5. Sends the validated, bounded activation payload to the existing Python sidecar through a narrowly defined typed IPC command.
6. Leaves install/update/remove, trust state, permissions and approval records under HLNA-owned policy and persistence.

Do not add a general-purpose filesystem command to WebView IPC. The UI must not supply arbitrary paths. The Rust host resolves known skill roots and canonical package IDs; the sidecar receives content only after host validation.

### Boundary and compatibility checks

- The parser's output is untrusted guidance, not trusted policy.
- Any `allowed-tools` field remains inert; active tool IDs are intersected with the existing host-owned allowlist and permission broker.
- Skill content must be size-bounded before it crosses IPC (the current JSONL frame cap is 1 MiB).
- Activation must not implicitly open arbitrary references, run scripts, or follow symlinks outside the package root.
- The desktop and overlay remain separate UI surfaces sharing the same authoritative backend; neither surface gains additional filesystem authority.
- The parser must be isolated behind a trait/interface so HLNA can replace the crate or parser without changing the skill lifecycle or Python model loop.

**Decision:** if a Rust parser is adopted, place it at the trusted Tauri host boundary and preserve the Python sidecar's isolated standard-library runtime. This is an architectural fit proposal only; no source or IPC change is made by this audit.


## 23. Tool ecosystem proof-of-fit — registry, catalog, discovery and execution

### Current HLNA boundary

The current implementation is intentionally small:
- `ChatService` offers one calculator function to the model and maps the one accepted tool name to a fixed adapter.
- The calculator constructs a host-owned `ActionRequest` and routes it through `CapabilityBroker.dispatch`.
- The broker applies exact policy rules, default-denies unknown actions, supports short-lived one-time approvals for interactive requests, and audits decisions without storing raw arguments or filesystem targets.
- The built-in skill catalog contains one Calculation skill. Skill tool IDs are checked against a host-owned supported-ID set; skill instructions add guidance but do not add handlers or change broker policy.
- There is no general tool registry, extension installer, MCP runtime, plugin runtime, deferred schema catalog, or external tool marketplace in HLNA today.

This is a good security starting point, but it is not yet a scalable tool ecosystem.

### Row-Bot donor findings

Pinned source: `siddsachar/row-bot` at `29f38e47f76e41ba86e866b5d91454f4fd4899c1`.

Useful patterns found in `src/row_bot/tools/registry.py` and `src/row_bot/agent_tool_catalog.py`:
- One central registry with stable tool identity and explicit enabled state.
- Persisted enablement/configuration, with atomic writes and fail-closed behavior when the saved configuration cannot be read.
- Passive metadata snapshots that avoid readiness probes and avoid evaluating dynamic descriptors.
- Unified catalog rows across core, MCP, plugin and custom-tool sources.
- Explicit unavailable/cached states, stable revisions, pagination and truncation rather than returning an unbounded catalog.
- Input validation for tool identifiers and caps on catalog size.
- Clear separation between tool catalog display and runtime handler registration.

Caveats:
- The registry is coupled to Row-Bot's application data paths, configuration format, tool base classes, plugin/MCP runtime and agent cache invalidation.
- It is not a drop-in registry for HLNA; importing it would bring application-specific assumptions and broad dependency/runtime coupling.
- A catalog row's enabled/configured/destructive/approval metadata is descriptive state. It must never replace HLNA's broker policy at invocation time.

### Hermes donor findings

Pinned source: `NousResearch/hermes-agent` at `a6d60eda2aa6d0bf59189a79647ca8e35600a141`.

Useful patterns found in `tools/registry.py` and `tools/tool_search_catalog.py`:
- Declarative registration of schema, handler, toolset membership and availability metadata in one registry entry.
- Tool modules register explicitly; a discovery test detects modules omitted from the declared import list.
- Tool availability checks have TTL caching and bounded catalog caches.
- Deferred tools are represented by compact search entries rather than injecting every full schema into every model request.
- The search catalog uses a local BM25 implementation with pre-tokenized documents, corpus statistics, exact/rare-term relevance gates and bounded result counts.
- Tool schemas can be retrieved separately after discovery, then invoked through a narrow bridge.
- Result/error text and concurrent execution are bounded in the executor.

Caveats:
- The registry and executor are deeply coupled to Hermes' runtime, plugins, transports, approvals, context handling, checkpoints, terminal backends and session persistence.
- The tool-search module imports `snowballstemmer`; its BM25 algorithm is inlined, but the catalog is not a zero-dependency drop-in.
- Hermes' broader executor supports concurrency and complex middleware; HLNA should not copy that complexity before a concrete use case and resource budget exist.

### Adoption decision

Adopt the **architectural patterns**, not either complete registry/executor:
1. Keep a canonical host-owned capability registry containing immutable identity, schema, handler binding, source/provenance, version, availability, and resource metadata.
2. Keep the user-facing tool catalog as a passive projection. Listing/search must not import/execute tools, probe external systems, or invoke handlers.
3. Keep configuration state (installed, enabled, configured, available) distinct from authorization. Every invocation still constructs an `ActionRequest` and passes through the existing broker immediately before dispatch.
4. Use compact metadata search and retrieve a full schema only for selected tools. Do not send the entire library's schemas to a small local model on every turn.
5. Keep default active tools minimal; load/connect optional toolsets only when enabled and relevant.
6. Execute sequentially by default. If later parallel execution is added, require explicit concurrency groups, idempotency classification, deadlines, cancellation, result-size caps and per-mission resource budgets.
7. Make source and extension state visible: builtin / local / MCP / plugin / imported, exact version/revision, publisher, license, permissions requested, and availability.
8. External MCP/plugin tools remain disabled until connection trust, process isolation, schema validation and broker mediation have been tested.

### HLNA first implementation slice — design only

A future host-side API can be split into four independent interfaces:
- `CapabilityRegistry`: immutable definitions and handler binding; no user-facing I/O.
- `CapabilityCatalog`: passive, paginated metadata projection and bounded search; no handler execution.
- `CapabilityPolicy`: the existing broker/policy engine remains the only authorization authority.
- `CapabilityDispatcher`: resolves the selected registry entry, validates arguments against its schema, constructs the canonical `ActionRequest`, and dispatches through the broker.

Do not let a skill, model response, MCP server or UI submit a Python/Rust handler pointer or arbitrary tool ID to execute. The trusted host resolves a known ID against the registry and policy snapshot.

For low resource use, begin with deterministic lexical/BM25 metadata search, not embeddings. The catalog should include names, short descriptions, source labels, tags and top-level parameter names; avoid indexing full schema bodies or lengthy documentation. Cache normalized metadata by registry revision and invalidate only when definitions/configuration change.

### Acceptance gates before code

- Registry definitions are deterministic and duplicate IDs fail closed.
- Catalog listing/search is passive and cannot trigger a handler or external availability probe.
- Disabled, unconfigured, unavailable and unauthorized are distinct states.
- Search returns a small bounded result set and never grants execution.
- Full schema retrieval is separate from tool invocation.
- Every invocation passes broker authorization immediately before handler execution.
- Model/skill/MCP input cannot choose the handler, risk level, approval token or policy effect.
- All tool result/error payloads are size-bounded before entering model context or persistent history.
- Sequential execution is default; no background worker pool or multi-agent fan-out is required for the initial library.
- Add tests for unknown/duplicate IDs, invalid JSON args, schema mismatch, unavailable tools, disabled tools, default-deny, approval mismatch/replay, cancellation and audit-sink failure.

**Decision:** HLNA should not import Hermes' or Row-Bot's full registry/executor. The best donor value is their catalog design, passive metadata snapshots, progressive schema exposure, bounded discovery and persisted enablement patterns. HLNA's existing broker remains authoritative and is a product-specific boundary worth preserving.


## 24. MCP protocol integration candidate — official Rust SDK

### Candidate and pinned inspection

- Project: `modelcontextprotocol/rust-sdk`, official Rust SDK, crate `rmcp`.
- Inspected commit: `eae4a0f275ac4ec5feaca2f06604c96d2808ff61` (3 December 2026).
- Repository adoption at inspection: approximately 4.2k stars; actively changing on the inspection date.
- Workspace Rust MSRV: 1.88.
- License is in transition: new code is Apache-2.0, but contributions not relicensed remain under their original MIT terms. The crate's LICENSE file documents this mixed provenance; package-level and transitive licence closure must be checked before shipping.
- The crate is feature-gated. Its baseline has Tokio, futures, Serde/JSON, tracing, indexmap, thiserror and supporting protocol dependencies. HTTP, child-process transport, OAuth, macros, server, and skill filesystem features are separately enabled.
- `transport-child-process` pulls Tokio process support and `process-wrap`; `transport-streamable-http-client-reqwest` adds HTTP client dependencies. The crate's default features include base64, chrono, macros and server; a client-only integration should disable defaults and explicitly select only needed features.

### Fit for HLNA

The official SDK is the strongest protocol implementation candidate if HLNA later needs to connect to MCP tools. It provides the protocol client, transports, schema types, lifecycle, cancellation and HTTP authentication mechanisms; implementing MCP JSON-RPC and transport behavior ourselves would be wasteful.

However, adopting the SDK does not solve the trust problem:
- A local stdio MCP server is an external process running with the user's OS identity unless separately sandboxed.
- A remote HTTP server can receive data and credentials and return untrusted schemas/results.
- The SDK's protocol-level capabilities are not HLNA authorization. Every discovered MCP tool still needs a host-owned identity, schema/size validation, explicit user enablement, and a brokered `ActionRequest` at call time.
- Tool annotations or server claims must not automatically authorize destructive or network-sensitive actions.
- OAuth token storage and refresh need a dedicated secret-storage design; never store tokens in skill files, conversation history or ordinary tool configuration.

### Adoption decision

**Record `rmcp` as the preferred MCP protocol SDK candidate, but do not add it to the current foundation or first usable release.** The current HLNA Tauri host is small and the present capability set needs no MCP client yet.

When a concrete integration use case exists:
1. Pin an exact SDK release/commit and verify the crate's actual license provenance and dependency closure.
2. Use `default-features = false`; select only client + the required transport/auth features.
3. Start with one explicitly configured server and one transport; do not auto-discover arbitrary executables or endpoints.
4. Require an explicit server trust/install step, show command/arguments/environment or endpoint/origin, and never inherit secrets by default.
5. Validate tool names, schemas, argument sizes, result sizes, server identity and protocol version.
6. Convert every MCP invocation into a host-owned HLNA capability request; broker authorization is mandatory and independent of MCP annotations.
7. Keep local child-process servers disabled until OS-level isolation is validated on Windows.
8. Test disconnect/reconnect, cancellation, oversized/malformed frames, schema changes, server impersonation, credential handling, and process cleanup.

**Decision:** use the official SDK rather than hand-implementing MCP if/when needed; defer all MCP runtime adoption until there is a user-facing integration requirement and a tested isolation/authorization design.


## 27. Whole-foundation dependency and integration comparison — revised decision

### Source evidence reviewed

Pinned Row-Bot source: `29f38e47f76e41ba86e866b5d91454f4fd4899c1`.

Its root `pyproject.toml` declares a large mandatory application dependency set, not merely a small agent runtime. Among the mandatory dependencies are FastAPI/Starlette/Uvicorn/websockets, Ollama, multiple LangChain provider packages, LangGraph and SQLite checkpointing, OpenAI/Anthropic/Google clients, search/retrieval packages, APScheduler, NumPy, keyring, pystray, pywebview, image/PDF/document libraries, and other integrations. Voice, browser, channels, MCP, embeddings and media are split into extras, but the published all-extras lock expands into a very large dependency closure (the existing HLNA license inventory recorded 2,596 package records across multiple scopes). Row-Bot's source is rich in directly relevant features, but adopting its full app/runtime would bring a broad mandatory stack and substantial product assumptions.

Pinned Hermes source: `a6d60eda2aa6d0bf59189a79647ca8e35600a141`.

Hermes has a deliberately more selective Python dependency policy: exact-pinned core dependencies, with provider-specific and heavier features separated into extras or managed environments. This is a better pattern for optional capability packaging. However, its desktop is a separate Electron application with a substantial pinned frontend dependency tree and a source-build requirement of Node >=26. The inspected desktop package includes terminal/PTY, browser, editor, virtualization, rich markdown, diagram/graph, drag-and-drop and extensive UI infrastructure. The desktop shell is not an appropriate drop-in for HLNA because HLNA explicitly owns its interface and has a Tauri/Rust host. Hermes' agent runtime is also tightly coupled to its own session, provider, tool, checkpoint, terminal and process abstractions.

HLNA current foundation:
- Already has a working Tauri v2/Rust host, Python sidecar, React/TypeScript desktop and separate overlay, Ollama adapter, SQLite conversation history, streaming/cancellation, and a default-deny capability broker.
- The currently working path is substantially smaller and has been verified by the user on Windows.
- Its main gap is breadth and maturity of reusable agent/skill/memory/tool subsystems, not absence of a functioning desktop/runtime foundation.

### Comparative conclusion

| Criterion | Row-Bot whole app | Hermes whole app | HLNA current shell + selective donors |
|---|---|---|---|
| Ready-made assistant feature breadth | Very high | Very high | Current baseline narrower; expandable |
| Mandatory dependency footprint | Broad, many integrations/providers in root dependencies | More selective core; optional extras and managed environments | Currently deliberately narrow |
| Existing HLNA Tauri/overlay compatibility | Low; substantial re-platform/integration | Low; Electron desktop conflicts with chosen host/UI ownership | High; preserve current surfaces |
| Tool/skill/memory donor value | High | Very high for skill progressive disclosure and adaptive agent patterns | Can adopt individual mature components |
| Security boundary compatibility | Requires mapping Row-Bot runtime/plugin execution to HLNA broker | Requires mapping Hermes execution/terminal/process model to HLNA broker | Existing broker remains authoritative |
| Resource predictability | Depends on enabled roots/extras; broad base | Better separation possible, but agent runtime can still launch expensive tools/processes | Best ability to enforce lightweight defaults |
| Migration and rollback risk | High | High | Lower; incremental, reversible |

### Revised foundation recommendation

**Do not replace the current working HLNA desktop/host foundation with either complete application.** Keep HLNA's Tauri + Rust host + Python sidecar + React/TS UI and the current broker as the product foundation for now.

This is not a claim that HLNA should continue reinventing everything. It is a selective source-adoption strategy:
1. Treat Hermes as the primary donor for agent/skill/memory behavior patterns and selectively adopt independently separable components after dependency, license, and security review.
2. Treat Row-Bot as a secondary donor for mature feature implementations and operational patterns (tool catalog, skill hub provenance/scanning, memory review/import, capability settings), but only extract narrowly bounded components with clear ownership and tests.
3. Prefer standalone libraries or well-defined protocols where they materially reduce maintenance (Agent Skills parser, official MCP SDK when needed).
4. Keep all UI/visual design first-party HLNA.
5. Avoid importing either full dependency graph, desktop shell, agent orchestration or plugin runtime.
6. Maintain one primary agent and on-demand tools/skills; optional heavy features are separate installs/extras, not resident defaults.

### What would change this recommendation

Reconsider a whole-foundation replacement only if a pinned, runnable proof-of-fit demonstrates all of:
- Windows build and packaged runtime can replace the current shell without losing overlay behavior or user-selected UI direction.
- Required feature subset works with Ollama/local models without cloud accounts.
- Default idle and active resource use fits the actual target hardware.
- Dependency closure and installer size are acceptable.
- License/provenance is complete.
- Existing broker/policy/audit boundaries can be retained or demonstrably replaced with equal or stronger controls.
- Migration cost is lower than selective adoption and the current implementation's maintenance burden.

**Decision status:** recommended direction, not a merge or irreversible foundation change. Existing Windows build remains the rollback baseline. No app source has been imported or replaced by this research.


## 28. Component donor shortlist — skills, memory and adaptive learning

### Hermes skills: primary behavior-pattern donor

Pinned source `tools/skills_tool.py` demonstrates the Agent Skills directory convention and progressive disclosure: listing returns compact name/description metadata; a separate view operation returns the instruction body and linked support files. It also has bounded discovery caching, platform/disabled-state filtering, path traversal checks and support for profile-scoped skill roots.

**Reuse:** format, list/view interaction, progressive loading, profile separation, cache invalidation approach and skill support-file organization.

**Do not copy wholesale:** its loader is coupled to Hermes configuration, plugin skill serving, environment/secret capture, provenance review, tool registry and session context. HLNA must add stricter file byte/count/depth and symlink-safe open/read handling before adopting a parser/loader. Skill text is untrusted guidance and cannot grant tools or permissions.

### Row-Bot skills hub: secondary package lifecycle donor

Pinned source `src/row_bot/skills.py` has a practical `SKILL.md` parser, bundled/user precedence, explicit enabled/pinned/on-demand states and activation metadata. Its skill hub adds source adapters, provenance, scanning and install flows.

**Reuse:** explicit source identity, user override rules, enable/pin/on-demand states, provenance display, review-before-install lifecycle and bounded activation metadata.

**Do not copy wholesale:** its implementation uses PyYAML and Row-Bot-specific runtime/data paths and has application-specific source adapters. The install and scanner code needs a separate security review before any extraction. No skill should execute bundled scripts or auto-install dependencies in HLNA's first skill phase.

### Hermes memory provider manager: reference, not an initial dependency

Pinned source `agent/memory_manager.py` has a provider abstraction with one built-in provider and at most one external provider, egress redaction, bounded prefetch timeouts, stuck-call admission gates, bounded shutdown drain and per-provider concurrency caps. This is mature operational engineering for pluggable memory backends.

**Reuse:** provider interface concepts, strict provider count, data-egress redaction, bounded prefetch/deadline behavior and stuck-provider containment.

**Do not copy wholesale:** it is tightly coupled to Hermes context/session/turn rules, provider tools, checkpointing, plugin API and concurrency model. External memory providers add privacy and resource costs; HLNA should begin with a local memory store and retrieval, not a remote provider plugin.

### Row-Bot memory and evolution: valuable model, large adoption cost

Pinned `src/row_bot/memory.py` is a compatibility wrapper over its knowledge graph. `memory_evolution.py` records bounded evidence, confidence, memory tiers, status, provenance/source context, supersession and a limited evolution journal. This is more sophisticated than simple key-value memory and is relevant to HLNA's long-term learning goals.

**Reuse:** explicit evidence/provenance, confidence, lifecycle states (active/archived/superseded/needs_review), user-authority precedence, review queue and bounded change journal.

**Do not copy wholesale yet:** the memory wrapper depends on Row-Bot's knowledge graph, vector index and broader extraction/reconciliation pipeline. Its graph/vector dependencies and background evolution require separate performance, privacy, correctness and license review. Do not let the assistant silently rewrite trusted user facts.

### HLNA recommended staged learning model

1. **Conversation history:** retain existing chat persistence as a separate transcript store.
2. **User-approved preferences:** explicit user corrections/preferences stored as local structured records with source, timestamp and user approval.
3. **Episodic workflow records:** store successful task recipes only when user-approved, with tool IDs/version, preconditions, outcome and evidence; no automatic script generation/execution.
4. **Semantic retrieval:** start with SQLite FTS5 and deterministic metadata filters; measure before adding embeddings/vector DB.
5. **Memory review:** provide inspect/edit/forget controls and provenance; candidate facts stay pending until confirmed where confidence/authority is insufficient.
6. **Adaptation:** adjust skill suggestions, tool selection and response/workflow preferences from approved feedback. Do not require fine-tuning or silently train model weights.

**Decision:** Hermes is the primary donor for progressive skill loading and memory-provider operational patterns; Row-Bot is the primary donor for skill provenance/lifecycle and evidence-based memory evolution concepts. Neither full subsystem is a drop-in. The first HLNA memory release should be local, structured, reviewable and retrieval-light.


## 29. Agent loop, tool registry and orchestration donor assessment

### Hermes conversation loop

Pinned `agent/conversation_loop.py` is the center of a mature turn lifecycle: request assembly, preflight, provider call, retries/fallbacks, tool rounds, response normalization, context compression, finalization and post-turn hooks. Its imports show that this is not a small portable loop: it binds to Hermes prompt/session metadata, retry state, provider adapters, prompt caching, compaction, plugin dispatch, observability and tool-execution helpers.

**Reuse:** lifecycle concepts and isolated algorithms where they can be extracted with tests (bounded retry policy, interruption semantics, tool-round accounting, context pressure estimation, finalization invariants).

**Do not transplant the loop:** it would effectively replace HLNA's chat service and require much of Hermes' agent/session stack. Keep HLNA's existing stream/cancel/host IPC flow and improve it in small, independently testable increments.

### Hermes tool registry

Pinned `tools/registry.py` provides a central ToolEntry model (schema, handler, availability, environment requirements, timeout, result cap and metadata), centralized discovery, dynamic schema overrides, scoped registrations and bounded error results. It also relies on import-time registration and a curated import list.

**Reuse:** declarative metadata shape, single source of truth for schemas/handlers, explicit availability checks, timeout/result-size metadata, discovery tests and bounded model-visible errors.

**Do not copy import-time registration or execution:** module imports can activate arbitrary application code; HLNA should use explicit built-in registration and declarative manifests, and keep the existing broker as the only authority for authorization. Tool metadata and schema availability must never equal permission.

### Row-Bot tool registry

Pinned `src/row_bot/tools/registry.py` persists enabled state and per-tool configuration, fails closed when saved config is unreadable, atomically writes config with a digest check, scopes settings dynamically, and exposes passive metadata snapshots without readiness probes.

**Reuse:** fail-closed unreadable config, atomic revision-checked persistence, separation of passive catalog from active readiness/execution, and bounded metadata snapshots.

**Do not transplant:** its registry is coupled to Row-Bot BaseTool, data paths, agent cache invalidation, integration catalog and config migration. It is a useful design donor, not a drop-in.

### Row-Bot agent orchestration

Pinned `src/row_bot/agent_orchestrator.py` contains a durable SQLite-backed parent/child orchestration state machine, legal lifecycle transitions, event records, steering queues, pagination and recovery-oriented coordination. This is valuable evidence for a future multi-agent workflow layer, but it introduces substantial durable state and orchestration complexity.

**Reuse later:** explicit lifecycle state machine, durable events, idempotent event IDs, legal transitions, bounded pagination and recovery tests.

**Defer:** multi-agent orchestration, delegation, concurrent child runs and persistent orchestration state. HLNA should first make one agent's sequential tool/skill execution robust. Optional bounded parallelism can follow only after resource controls and cancellation/recovery are proven.

### Revised donor priority

| Priority | Donor | Adoptable scope | Current decision |
|---|---|---|---|
| 1 | Hermes skills | Progressive disclosure and directory conventions | Design/implement HLNA-owned equivalent after foundation review |
| 2 | Hermes tool registry | Metadata contract, availability, timeout and result caps | Map into existing broker/Phase A plan |
| 3 | Row-Bot tool registry | Fail-closed config, atomic writes, passive snapshots | Borrow patterns when registry persistence is built |
| 4 | Row-Bot memory evolution | Evidence/provenance/review model | Design local memory around these concepts |
| 5 | Hermes memory manager | Provider isolation and bounded calls | Defer external providers |
| 6 | Row-Bot orchestration | Durable lifecycle/event model | Defer multi-agent work |
| 7 | Hermes conversation loop | Retry/turn lifecycle algorithms | No loop transplant; improve current service incrementally |

**Overall:** the strongest path is to reproduce the useful *capabilities and reliability patterns* within HLNA's existing runtime, not to embed either donor's agent runtime. This keeps the product closer to the requested Hermes experience while controlling dependencies, idle work and resource consumption.
