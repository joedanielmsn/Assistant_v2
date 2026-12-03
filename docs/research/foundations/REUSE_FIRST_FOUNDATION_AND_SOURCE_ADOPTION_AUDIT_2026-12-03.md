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


## 14. Agentic interface component candidate — assistant-ui

A further strong candidate emerged from inspecting Hermes Desktop's actual renderer. Hermes uses `@assistant-ui/react` rather than implementing every chat interaction itself. The upstream component/runtime library is independently maintained and can be connected to a custom backend.

### Evidence at pinned source

- Repository: [assistant-ui/assistant-ui](https://github.com/assistant-ui/assistant-ui)
- Immutable revision inspected: `48afd2edc1a0dbb63996755a48ebd26fa8fb1614` (3 December 2026).
- Licence: MIT.
- Approximate GitHub adoption signal: 13.5k stars / 1.4k forks at inspection time; actively pushed on 3 December.
- Current `@assistant-ui/react` package version at that revision: `0.15.38`.
- React peer compatibility: React 18 or 19.
- Runtime options include:
  - `LocalRuntime` with a custom `ChatModelAdapter` for a custom API.
  - `ExternalStoreRuntime` for an application that already owns message state and persistence.
  - `AssistantTransport` for a backend that streams richer agent state and accepts commands, rather than only text deltas.
- The library supplies composable chat/thread/composer primitives, streaming UX, message parts, tool-call and generative UI patterns, inline approval components and accessibility support.

### HLNA fit

HLNA already owns conversation history in SQLite and has a Rust/Tauri host with typed IPC. The most appropriate initial integration to prototype is likely `ExternalStoreRuntime` backed by the existing host IPC and SQLite history. This keeps HLNA's backend as the authority for conversation persistence and cancellation. As the agent loop grows to expose task plans, tool activity, approval requests and subagent state, evaluate `AssistantTransport` so the UI can render real agent state rather than reconstructing it from plain text.

The library does **not** require adopting Hermes' Electron shell, gateway or Python runtime. Tauri can remain the native host. However, the current HLNA renderer is vanilla TypeScript, so using assistant-ui requires a controlled move to React (Vite React plugin and a React entry point). That is a meaningful renderer change, but it replaces a substantial amount of bespoke chat UI with a maintained component/runtime ecosystem.

### Resource and scope caveats

- This is UI-side JavaScript/React overhead, not model GPU usage. It must still be measured in the packaged Tauri app.
- The package brings React and its own runtime dependencies (assistant-ui core/store/tap, assistant-stream, Radix UI, Zod, Zustand and supporting packages). Do not add Hermes Desktop's full dependency list, Electron, Tailwind v4, Nanostores or its entire component tree just to use assistant-ui.
- Assistant-ui's approval components are presentation only. They do not enforce permission policy; every consequential action must still be approved and enforced by HLNA's host/broker.
- Hermes' components themselves are coupled to Hermes gateway stores, profile/session state and internal design tokens. Reuse the standalone library and selected patterns, not Hermes' full desktop frontend.

### Disposition

**Priority UI proof-of-fit candidate** for replacing the hand-built chat surface while retaining Tauri and the existing Rust/Python backend. Do not migrate the whole renderer until a small prototype proves:
1. streaming through the current `chat.start` / `chat.next_event` IPC,
2. history hydration from SQLite,
3. cancellation and errors,
4. selected-skill receipts and future tool/approval UI,
5. acceptable packaged memory/startup overhead,
6. compatibility with HLNA's liquid-glass visual direction.

Pinned primary sources:
- [assistant-ui package metadata](https://github.com/assistant-ui/assistant-ui/blob/48afd2edc1a0dbb63996755a48ebd26fa8fb1614/packages/react/package.json)
- [MIT license](https://github.com/assistant-ui/assistant-ui/blob/48afd2edc1a0dbb63996755a48ebd26fa8fb1614/LICENSE)
- [LocalRuntime guide](https://github.com/assistant-ui/assistant-ui/blob/48afd2edc1a0dbb63996755a48ebd26fa8fb1614/apps/docs/content/docs/runtimes/custom/local-runtime.mdx)
- [ExternalStoreRuntime guide](https://github.com/assistant-ui/assistant-ui/blob/48afd2edc1a0dbb63996755a48ebd26fa8fb1614/apps/docs/content/docs/runtimes/custom/external-store.mdx)
- [AssistantTransport guide](https://github.com/assistant-ui/assistant-ui/blob/48afd2edc1a0dbb63996755a48ebd26fa8fb1614/apps/docs/content/docs/runtimes/custom/assistant-transport.mdx)

### Updated agentic UI decision

The best next UI direction is **Tauri + React + assistant-ui**, not Hermes Electron Desktop. It retains HLNA's native host and local backend while adopting a mature assistant UI runtime. The custom HLNA work should focus on the adapter, product-specific panels and visual identity, not basic chat/thread/streaming primitives.
