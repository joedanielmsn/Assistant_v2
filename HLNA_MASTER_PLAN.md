# HLNA — Master Product, Architecture & Execution Plan

**Status:** Final foundation recommendation prepared — 30 November 2026; awaiting user approval  
**Scope:** One complete HLNA monorepo: product, research, source reuse, application, builds, installers, tests, releases, and maintenance  
**Implementation status:** Final foundation recommendation is documented; application implementation has not started. No candidate source has been copied. No candidate code is considered integrated until recorded in the source-reuse register and verified against a pinned upstream revision.

**Repository rule:** `joedanielmsn/Assistant_v2` is the single complete HLNA repository. Do not create, use, or depend on a separate app repository. Keep planning documents at the root and place the application, upstream source forks/adaptations, build systems, platform adapters, and release tooling in this same repository. Windows is first for implementation; CachyOS/Linux remains required.

## 1. Executive direction

HLNA is a polished, local-first personal AI assistant for Windows first, with CachyOS/Linux as a required supported platform. Its character should be warm, calm, natural, capable, and approachable, with inspiration from Helena in ARK. It should feel like one coherent desktop companion—not a robotic command console, a collection of unrelated AI apps, or an autonomous system that silently acts without the user's understanding.

The central development principle remains:

> **Reuse mature software wherever it creates a better product; integrate it behind clear HLNA-owned boundaries; write custom code only for the gaps and the experience that makes HLNA distinct.**

This is not a commitment to any one framework. A component may be replaced when source inspection and a focused comparison show a materially better fit. Avoid rewriting a working subsystem merely to make every part use the same programming language.

### Current strategic recommendation

No foundation has been selected. The strongest current whole-assistant candidates are **Row-Bot** (Apache-2.0, actively maintained, broadest feature coverage in this pass, sophisticated approval UX and adaptive learning; runtime footprint on modest hardware remains unmeasured), **LaRuche** (Rust/Tauri, broad feature coverage and compact release), **Sentient** (a sophisticated approval and task architecture, but AGPL-3.0-only and still alpha), and **Athen** (MIT, Rust/Tauri, Ollama/llama.cpp, Windows and CachyOS packaging; latest release and main-branch activity observed 24 July 2026, with feature and security gaps). Row-Bot is the strongest full-product candidate, not yet the recommended winner; Athen remains a lightweight-native alternative pending renewed maintenance and security validation. **PicoClaw** is a possible lightweight Go agent backend, with a ToolApprover hook that could connect every agent tool call to an HLNA-owned Rust broker, but it lacks a native desktop shell and upstream activity has been quiet since August 2026. **Conduit** remains a strong reference for a Rust-owned desktop trust boundary, MCP consent and Windows workflow confinement, but is not a complete personal assistant. **Pan-Agent** and **JARVIS** remain selective Windows/action-layer references; **Operance** informs typed OS actions; **Touri** informs isolated workspaces; **Arapuca** is a promising but immature cross-platform process-sandbox candidate.

The source audit has shown that built-in approval systems cannot be adopted unchanged. LaRuche has direct MCP/CLI registry-dispatch paths and can convert an unresolved Ask decision into Allow for tools classified Safe. Sentient has a strong attended approval loop, but regular tasks use broad plan-level consent and swarm/subagent/proactive routes disable the normal approval flow. HLNA therefore needs its own deterministic, default-deny capability broker across every execution route. See [UNATTENDED_EXECUTION_AND_APPROVAL_AUDIT.md](UNATTENDED_EXECUTION_AND_APPROVAL_AUDIT.md).

Resource efficiency is now a first-class architectural requirement without reducing the full feature vision: one shared model/runtime service, modular on-demand capabilities, bounded concurrency, deterministic model-free learning on the hot path, and occasional LLM-assisted reflection. Row-Bot also includes an on-demand, hardware-aware llama.cpp runtime with pinned downloads, one-model-at-a-time serving and idle GPU release; this can provide a fresh-install local fallback while preserving Ollama as the preferred existing provider. PicoClaw is also a possible lightweight Go agent-backend contender: its per-tool ToolApprover process-hook interface could route tool calls through an HLNA-owned Rust broker, provided the hook is mandatory, fail-closed, and launched with a sanitized environment. It remains a backend candidate, not a desktop shell or sandbox. PicoClaw's procedural self-evolution loop is now a useful implementation reference: capture completed turns cheaply, cluster repeated successful workflows in a cold path, create reviewable skill drafts, and promote changes only through HLNA's own approval and rollback controls. See [LIGHTWEIGHT_RUNTIME_AND_ADAPTIVE_LEARNING_CANDIDATE_AUDIT.md](LIGHTWEIGHT_RUNTIME_AND_ADAPTIVE_LEARNING_CANDIDATE_AUDIT.md). See [ROW_BOT_FOUNDATION_AND_SECURITY_AUDIT.md](ROW_BOT_FOUNDATION_AND_SECURITY_AUDIT.md) for the current whole-assistant finalist analysis. See [ROW_BOT_ADOPTION_PLAN.md](ROW_BOT_ADOPTION_PLAN.md) for the conditional proof-of-fit gates. The next step is to complete the focused source, licensing, Windows packaging and local-model fit comparison. Then present one evidence-backed foundation recommendation for the user's decision. Do not begin a large integration before that decision. Once selected, all implementation and release work stays in this repository.

## Current foundation recommendation — 30 November 2026

The research phase is consolidated. **Row-Bot v5.4.0 is the preferred foundation candidate**, with LaRuche v1.7.0 as the fallback. This is a recommendation pending explicit user approval, not an accepted foundation decision. The preferred upstream commit is 29f38e47f76e41ba86e866b5d91454f4fd4899c1 (Apache-2.0). The tag object is unsigned while its target commit is verified signed.

Use Row-Bot as one coherent application base rather than blending multiple assistant runtimes. Reuse its UI, agent runtime, provider abstraction, memory, adaptive learning, workflows, browser, voice, channels and integrations where they pass review. HLNA must own the no-telemetry build, universal deterministic broker, fail-closed OS sandbox, platform desktop-automation adapters, resource profiles and identity. Do not ship the CUA Driver or its PostHog telemetry. Disable/remove install statistics. Windows packaging requires a WebView2 runtime preflight; CachyOS KDE Wayland needs a separate native portal implementation and package validation.

The complete authoritative decision and implementation plan is [FINAL_FOUNDATION_AND_IMPLEMENTATION_BLUEPRINT.md](FINAL_FOUNDATION_AND_IMPLEMENTATION_BLUEPRINT.md). It supersedes earlier notes that still described LaRuche/Sentient or a modular hybrid as the leading route. The only user decisions before source import are:
1. Approve Row-Bot v5.4.0 as the base (or request the LaRuche fallback review).
2. Choose HLNA's distribution license. Apache-2.0 is the recommended alignment, but remains the user's choice.

## 2. Product goals and non-goals

### Goals

- A dependable desktop assistant installable by a non-developer on a fresh supported OS.
- Local-first operation, with local data and local models as the default.
- Ollama as the normal first-run local provider; llama.cpp as an optional alternative; cloud providers only when explicitly configured.
- Useful chat, memory, tools, specialist agents, long-running missions, skills, routines, and eventually browser/computer use.
- A clear permission center and understandable activity history.
- Optional voice and optional screen context, both visibly controllable.
- Low idle resource use and sensible behavior on modest hardware.
- Windows first for implementation and validation; CachyOS/Linux remains a required supported platform.
- No telemetry, product analytics, or silent data collection.
- Replaceable internals without fragmenting the user experience.

### Non-goals

- Rebuilding an existing agent framework from scratch.
- Combining multiple complete assistant applications into one.
- Running several competing memory databases, agent loops, or browser automation engines.
- Making Docker, Node, Python, Go, Rust, or developer tooling prerequisites for end users.
- Continuous screen capture or always-on microphone as a default.
- Giving an LLM unrestricted authority over the operating system.
- Treating every possible feature as a launch requirement.

## 3. Product experience

HLNA should be conversational first, with a capable workspace around it. The interface should make it easy to understand:

- What HLNA knows and where that information came from.
- What task it is working on and what remains.
- Which tools or external services it intends to use.
- What permission is needed and what exact action is being approved.
- Whether microphone, screen awareness, or background routines are active.
- How to pause, cancel, review, correct, export, or delete information.

The product should be calm and polished rather than over-animated or excessively chat-centric. A central conversation surface can coexist with an activity/task view, memory and knowledge controls, skills, settings, and permissions.

## 4. Architecture principles

### 4.1 HLNA-owned product layer

HLNA must own:
- Brand, UI, onboarding, settings, and accessibility.
- Permission policy and approval UX.
- Canonical user data contracts and data-management controls.
- Provider abstraction and model selection policy.
- Optional specialist-model evaluation: BotPsy-0.8B may be tested for generic, low-risk, non-sensitive tool routing only. Its 0.53 GB Q4 / 0.81 GB Q8 GGUF is attractive for constrained hardware, but it requires thinking mode and is explicitly not intended for personal or other sensitive information. It is not the general assistant model or a security/approval authority. See [BOTPSY_SMALL_AGENT_MODEL_AUDIT.md](BOTPSY_SMALL_AGENT_MODEL_AUDIT.md). Compare it with the current Qwen3.5-2B baseline and Toolcall-2B Q4 before choosing the default local agent model; see [LOCAL_AGENT_MODEL_COMPARISON.md](LOCAL_AGENT_MODEL_COMPARISON.md).
- Task/activity model and user-visible mission states.
- Process lifecycle, resource budgets, and OS integration.
- Integration adapters and compatibility boundaries.
- No-telemetry policy and release configuration.

### 4.2 Desktop shell

Preferred direction: **Tauri + React + TypeScript**, with a Rust host for lifecycle, process supervision, secure IPC, OS integration, data paths, settings, and resource coordination.

This is a preferred boundary, not a reason to discard a better mature shell if the audit shows that retaining an upstream shell materially reduces risk and work. Avoid maintaining two desktop shells.

### 4.3 Agent execution foundation

Do not decide prematurely between a complete existing assistant and a reusable runtime library.

- **Whole-assistant route:** fork or integrate one mature personal-assistant runtime only after source, licensing, approval-path, local-model and Windows packaging audits.
- **HLNA security route:** implement one deterministic, default-deny capability broker in the host boundary. Do not rely on a candidate's UI approval layer as the sole enforcement point.
- **OS-action route:** use typed capability contracts with separate Windows UIA/WGC and KDE Wayland portal adapters.
- **Sandbox route:** evaluate Arapuca for isolated code/build/test workloads; sandboxing is separate from authorization and must fail closed.
- **Specialist donors:** reuse isolated features from Pan-Agent, JARVIS, Operance, Touri and other candidates only when they fit the selected runtime and license.
- **Fallback:** a smaller proven runtime or minimal HLNA adapter may be preferable to forcing an unsuitable foundation.

One active agent execution engine only. Other projects may contribute isolated libraries, design patterns, or skills, but not parallel orchestrators.

### 4.4 Providers

HLNA owns a stable provider interface. Initial priority:
1. Ollama local provider.
2. llama.cpp-compatible provider as an optional route.
3. Optional cloud adapters, disabled until the user configures them.

Capability discovery should cover text generation, tool calling, structured output, vision, embeddings, and context limits. Route specialist work to another model only when it produces a clear benefit. Do not require multiple models for the first usable release.

### 4.5 Data and memory

Use one canonical local data layer. SQLite is the preferred initial choice; FTS5 is a practical first retrieval method. Add vector retrieval only when an evaluated use case justifies its extra complexity and resource cost.

Keep conversation history, explicit memories, project knowledge, task records, and learned procedures logically distinct. A single API and clear provenance should prevent duplicate or contradictory stores.

### 4.6 Tools, MCP, browser, and OS actions

Support MCP where it provides a useful interoperability boundary, plus native HLNA adapters where direct integration is safer or simpler. Tool outputs and external content are untrusted input.

Choose one primary browser automation engine after the source audit. Keep browser actions distinct from OS-level computer control. Do not promise native Wayland automation until proven on supported desktops.

## 5. Foundation comparison and decision gate

Read [FOUNDATION_COMPARISON.md](FOUNDATION_COMPARISON.md), [INITIAL_SOURCE_AUDIT.md](INITIAL_SOURCE_AUDIT.md), [CANDIDATE_EXPANSION_AUDIT.md](CANDIDATE_EXPANSION_AUDIT.md), and [UNATTENDED_EXECUTION_AND_APPROVAL_AUDIT.md](UNATTENDED_EXECUTION_AND_APPROVAL_AUDIT.md). The current comparison is between a small number of whole-assistant candidates, with LaRuche and Sentient as the strongest complete-runtime contenders and Conduit as a security-boundary reference. No candidate has been approved.

The decision must account for the cost of replacing or wrapping each candidate's security model, not just the number of features it already has. Evaluate:
- License and provenance, including whether AGPL source reuse is acceptable.
- Maintainer activity, release maturity, build reproducibility and Windows installer quality.
- Local Ollama tool-calling fit on the known modest hardware.
- Agent loop, tool contracts, task recovery and memory.
- Approval semantics across chat, MCP, tasks, swarm, subagents, schedulers, voice and channels.
- Whether every invocation can be forced through the HLNA-owned broker.
- Process isolation that works on a fresh Windows install without Docker.
- Windows UIA/WGC and KDE Wayland portal integration.
- Runtime resource use, idle background work and gaming impact.
- Total maintenance burden of the fork and all adapted upstream components.

### Decision rule

Choose the foundation that minimizes total work and long-term risk while delivering a dependable first release. Prefer one complete assistant runtime, then add narrowly scoped adapters and libraries. Do not merge multiple full assistants or maintain competing agent loops. A focused proof-of-fit should validate only the highest-risk boundaries; reuse upstream tests and avoid broad exploratory testing.

## 6. Security and permissions

Read [SECURITY_AND_PERMISSIONS.md](SECURITY_AND_PERMISSIONS.md).

The permission system is an HLNA-owned product capability. The model cannot grant itself permissions. Policy decisions must be enforced deterministically outside the model and at the tool boundary.

Use four user-understandable policy outcomes:
- **Allow:** narrowly scoped, low-risk operation can proceed.
- **Log:** operation can proceed under a defined policy and is visible in activity history.
- **Ask:** execution pauses for approval of the exact action and arguments.
- **Block:** operation is not available.

Capabilities should be scoped by tool, workspace, target application, agent, and task where appropriate. Specialist agents inherit no extra authority merely because they are agents. Approval must not silently extend to changed arguments or unrelated future actions.

## 7. Agents, missions, and skills

Read [MISSIONS_MEMORY_AND_SKILLS.md](MISSIONS_MEMORY_AND_SKILLS.md).

The user should interact with one main assistant. Specialist agents can be delegated bounded subtasks. Long-running work should be represented as a mission with an objective, plan, steps, status, progress, required permissions, outputs, and recovery information.

Skills should be portable, reviewable packages with instructions, tool requirements, dependencies, configuration, documentation, and declared permissions. Installation and permission grants require user review. A marketplace is a later possibility, not a launch dependency.

## 8. Resource and platform strategy

Read [RESOURCE_AND_PLATFORM_PLAN.md](RESOURCE_AND_PLATFORM_PLAN.md).

Design for a modest laptop with 16 GB RAM and 4 GB VRAM as a practical reference point. Use lazy loading, concurrency limits, idle unloading, and minimal background services. Do not run screen capture, voice recognition, or extra agents continuously by default. Foreground responsiveness takes priority; optional heavy features should be pausable and should back off during gaming or other high-load use.

Windows is the first implementation and validation target because the CachyOS machine is temporarily unavailable. CachyOS/Linux remains a required release target. State native Wayland, XWayland, X11 and Windows capabilities honestly. Fresh-install packaging must bundle or provision required runtimes; end users should not need a development environment.

## 9. Voice and screen awareness

Voice is optional and local-first. Evaluate sherpa-onnx for offline speech recognition, text-to-speech, and voice activity detection. Start with push-to-talk and visible microphone/mute state. Wake-word support is conditional on acceptable idle resource use.

Screen awareness is optional and off by default. It requires explicit opt-in, visible active/paused state, a global pause/disable control, capture scope controls, local retention/deletion controls, and resource limits. Do not make Screenpipe a core dependency. Audit its current license and redistribution terms before any use; older permissively licensed revisions do not automatically grant rights to use current code.

## 10. Privacy, data ownership, and telemetry

- No product analytics or telemetry.
- Local storage by default.
- Cloud access is explicit and provider-specific.
- Secrets must not be stored in prompts, plain logs, or tool outputs.
- Users can inspect, correct, export, and delete personal memory and task data.
- Screen and microphone access are separately controlled.
- Logs should be useful for troubleshooting while minimizing sensitive content.
- Updates, model downloads, and optional services must be visible and cancellable.

## 11. Source reuse and licensing

Read [SOURCE_REUSE_REGISTER.md](SOURCE_REUSE_REGISTER.md).

Before copying, vendoring, linking, or distributing any component:
1. Identify the authoritative upstream repository.
2. Pin the exact commit/tag.
3. Inspect the license at that revision and the exact files being reused.
4. Audit bundled assets, models, submodules, and transitive dependencies separately.
5. Record exact paths, modifications, integration method, and notices.
6. Document update strategy and replacement path.

Do not assume a GitHub mirror is authoritative if upstream development occurs elsewhere. Do not infer a whole project's license from its README badge. Copyleft, commercial, and mixed-license dependencies require deliberate review before distribution.

## 12. Execution roadmap

The authoritative staged plan is [ROADMAP.md](ROADMAP.md). In brief:
1. Finish foundation and license selection.
2. Prove the selected route on Windows with Ollama, broker-mediated tool execution, exact approval/denial, cancellation and persistence.
3. Build the branded application, source integrations, dependencies and release tooling inside this repository.
4. Implement the HLNA capability broker and route every invocation path through it.
5. Add core assistant features, memory, tasks, bounded delegation and skills.
6. Add browser and Windows desktop actions.
7. Add optional voice and screen context.
8. Port and package for CachyOS/Linux, including KDE Wayland portals.
9. Produce and harden Windows and CachyOS installers.
10. Refine runtime performance, accessibility and upstream maintenance.

All stages occur inside `joedanielmsn/Assistant_v2`; there is no separate application repository.

## 13. Testing philosophy

Minimize low-value repeated testing, not essential validation. Prefer upstream-tested software and focused integration checks. Automate repeatable checks and consolidate user-run commands into large, clear batches.

Release-critical checks must include clean install/startup, local chat, persistence, permission enforcement, cancellation, critical tool paths, data migration, uninstall/data retention, and platform packaging. Security-sensitive paths cannot be waived merely to save time.

## 14. Immediate next actions

1. Finish source-level approval-path audits for the leading candidates and verify all unattended invocation routes.
2. Complete the Arapuca Windows AppContainer and Linux prerequisites audit; identify what must be tested on Windows before adoption.
3. Compare total integration and maintenance effort for LaRuche, Sentient and a Conduit-inspired HLNA trust boundary.
4. Resolve source-license implications before copying any candidate code, especially AGPL-3.0-only projects.
5. Verify clean Windows build/installer paths and small-model Ollama tool-calling compatibility.
6. Present one evidence-backed foundation recommendation to the user before implementation.
7. After the decision, create the application structure and all build/release tooling inside this repository.


## 15. Definition of success

HLNA succeeds when a non-developer can install it on supported fresh Linux/Windows systems; local chat and persistence work on modest hardware; tools and agents operate through clear permissions; sensitive actions require approval; platform limits are communicated honestly; voice and screen awareness are optional; telemetry is absent; users can inspect and control their data; and the result feels like one coherent, calm, capable HLNA product.

---

**Guiding principle:** Build the best HLNA product by standing on the strongest existing work, not by rebuilding everything ourselves. Keep the user in control, keep the system efficient, and spend custom development effort only where it creates real HLNA value.


## 16. Initial source-audit update — 29 November 2026

The first source-level pass is now substantially complete. The latest audit ranks Goose Desktop as the leading whole-app candidate to validate, with Goose oi-kit as the Tauri/Rust alternative. Goose Desktop has a strong integrated permission pipeline in Approve/SmartApprove modes, but its default Auto mode approves every tool; HLNA must remove Auto and compile telemetry/OTel out. Pan-Agent is now a component source for Tauri/React patterns and Windows-native automation, not an unmodified whole-app base: its stock desktop chat does not send tool schemas, its tool catalog is not a tool-execution integration, and its toggle route is unimplemented. Interpreter Workstation remains a permission/runtime reference but its installer is too large for HLNA's lightweight target. See [INITIAL_SOURCE_AUDIT.md](INITIAL_SOURCE_AUDIT.md) and [FOUNDATION_COMPARISON.md](FOUNDATION_COMPARISON.md) for the latest evidence.


## Platform-priority update — 29 November 2026

**Execution order revised by user:** Windows is now the first development and proof-of-fit target because the user currently cannot access the CachyOS machine. CachyOS/Linux remains a required supported platform and is not being removed from the product scope.

The immediate proof-of-fit should therefore begin on Windows and prioritize: clean launch/build path, local Ollama chat, safe tool execution, exact-action approval, changed-argument reapproval, cancellation, session persistence, and a realistic Windows installer path. Linux packaging and desktop automation are the next platform gate once the CachyOS machine is available.

For platform comparison, distinguish Windows UI Automation from Linux X11/XWayland support. Do not describe X11-based automation as native Wayland support. Candidate rankings and the weighted rubric should reflect the current Windows-first execution order while retaining Linux compatibility as a release requirement.

This is a sequencing change only; it does not authorize dropping the preferred Tauri/Rust architecture, the local-first principles, or the requirement to select the foundation using source evidence.


## Foundation source-audit update — 29 November 2026

The latest source review supersedes the earlier shortlist:
- **Goose Desktop** is the leading whole-app candidate to validate. Its current Windows installer is about 155.9 MiB, it has a Rust agent backend and MCP extension system, and its integrated inspection pipeline can ask before unknown or mutating tools in Approve/SmartApprove modes. Critical changes for HLNA: remove Auto mode (the default currently approves every tool), compile telemetry and OpenTelemetry out, and add Windows computer control.
- **Goose oi-kit** is the Rust-native alternative if keeping Tauri is a stronger requirement than minimizing integration work. The crate is alpha and requires an HLNA host for persistence/effects, permissions, tools, UI and packaging.
- **Pan-Agent** is no longer treated as a ready-made whole-app base. Its normal desktop chat request does not send tool schemas; the /v1/tools catalog is not a tool-execution integration and the toggle route is unimplemented. It remains valuable for Tauri/React patterns and Windows-native Go automation tools that can be exposed through MCP under Goose's permission engine.
- **Interpreter Workstation** remains a reference for structured permissions and durable goals, but its approximately 793 MiB Windows installer conflicts with HLNA's lightweight requirement unless a genuinely smaller modular build is proven.

The next gate is one focused Windows comparison: Goose Desktop with Auto disabled, telemetry removed and a constrained Pan-derived MCP automation server versus oi-kit hosted in Tauri. Validate local Ollama, exact-action approvals, unknown-tool denial, changed-argument reapproval, cancellation, persistence, and installer size. No implementation or foundation selection is authorized by this audit update.


## 2026-11-29 research reset — candidate and technology choices reopened

The master plan remains the product-vision reference, but the implementation direction is deliberately reopened. The user has explicitly authorized changing any current idea, architecture choice, framework or source candidate whenever that produces a better HLNA product. No previous Tauri/Electron, language or foundation preference is a hard requirement.

The expanded research now includes:
- **Sentient** — strong unified personal-assistant architecture: one agent loop for chat/tasks/helpers/proactivity/voice, local model roles, memory, approval policy and stop controls. Alpha, Electron/Python, AGPL-3.0, unsigned/unreleased Windows packaging; target hardware performance remains unproven.
- **Conduit** — strong Tauri/Rust desktop/workflow candidate with local-only model enforcement, Ollama, MCP consent, agents, workflows, scheduling and approval inbox. Release candidate, AGPL-3.0-only, unsigned installers; current computer-use scope is folder-confined command/file work.
- **Personal Jarvis / Dodaios** — broad assistant product candidate with agents, missions, routines, memory, voice, MCP, browser and desktop control. Linux desktop control is X11 rather than native Wayland; exact source/build/policy audit remains open.
- **Goose Desktop / oi-kit** — still a strong Rust agent/runtime option, but its default Auto mode and telemetry build features require changes, and Windows desktop control is a gap.
- **Monaw** — useful Windows permissions, approval-ticket, workspace diff and sandbox reference.
- **Pan-Agent, NOVA and Interpreter Workstation** — selective automation, packaging and policy/runtime references respectively, not presumed foundations.

The full evidence, licensing notes, caveats, ranking and next source-audit checklist are maintained in [CANDIDATE_EXPANSION_AUDIT.md](CANDIDATE_EXPANSION_AUDIT.md).

Product-level constraints remain: local-first defaults, no telemetry/product analytics, explicit user-facing permissions, deterministic enforcement outside the model, one active agent loop, one policy boundary, one canonical memory system, Windows and Linux/CachyOS support, and optional screen awareness off by default. Native Wayland support must be stated honestly.

**No foundation is selected. No candidate code has been copied or merged. Assistant_v2 remains the sole HLNA repository and is where implementation will begin after selection.** The next step is source-level comparison and a focused Windows proof-of-fit across the best candidates, followed by a credible Linux/CachyOS plan.


## 2026-11-29 LaRuche source-audit update

LaRuche is now a leading technical-fit candidate: Tauri/Rust, native Windows computer control, local Ollama/llama.cpp, SQLite/FTS memory, agents, schedules, watchers and very small measured Windows/Linux installers. Its beta repository reports 741 tests. However, the source audit found that MCP and CLI call the tool registry directly and bypass the chat approval broker; the MCP token is opt-in; the LLM judge can approve sensitive actions; unattended approval defaults are permissive; grants are pattern-based; and shell/Python run on the host unless Docker is enabled. It is not safe to adopt unchanged.

The product plan now requires one HLNA-owned universal capability broker through which every tool entry point must pass, including chat, MCP, CLI, scripts, schedules, helpers and messaging channels. Approvals bind to exact action arguments and target; model judgments never authorize consequential actions; unattended contexts fail closed; code execution requires a real sandbox; local tool endpoints authenticate by default.

Additional candidates from the second sweep (xopc, Thoth, SenClaw, Nekko Agent and zanto) are documented as exploratory references. The full comparison and exact source findings are in CANDIDATE_EXPANSION_AUDIT.md. No foundation has been selected; all future implementation will remain in Assistant_v2.


## 2026-11-29 expanded candidate direction (research hypothesis only)

Recent research suggests testing a modular hybrid against a whole-app fork: an HLNA-owned desktop shell and universal capability broker, a replaceable personal-assistant runtime, platform-specific OS adapters, an optional channel gateway, and isolated specialist workspaces. This may better satisfy Windows + native KDE Wayland, local-first operation and strict permissions than forcing one upstream repository to solve every layer. It is not yet an architecture decision; compare integration cost, packaging, reliability and ongoing maintenance against LaRuche, Sentient, Conduit and JARVIS before choosing.

Additional references: OpenClaw for gateway/channels/nodes; Operance for typed Wayland actions; Touri for isolated coding-agent workspaces; JARVIS for Windows personal-assistant UX; Leon for product tone; Proactive Agent for local voice/proactivity; cedricziel/assistant for Rust skills orchestration. Full evidence and limitations are in CANDIDATE_EXPANSION_AUDIT.md.


## 2026-11-29 security-core reassessment (research, not a foundation decision)

The latest source audit shows why we should not select by feature breadth or installer size alone:
- LaRuche is lightweight and complete, but its current approval path can use an LLM judge as an authorizer, defaults unknown tools to Safe, and allows unresolved unattended approvals unless strict mode is enabled. A secure HLNA fork would replace the approval core.
- Sentient has the strongest inspected approval model (effective-risk rules, unprompted-origin restrictions, untrusted-content outbound reapproval, scoped grants), but its default code backend silently falls back to a normal local process if Docker is unavailable. That is not a real sandbox. It is alpha, unsigned on Windows, and lacks Linux installers.
- Conduit has a strong Rust-owned trust boundary, fail-closed MCP consent and Windows workflow confinement, but it is a workspace rather than a complete personal assistant; its confinement is not perfect and it has no native Wayland automation.

Therefore the modular approach deserves a costed comparison: a mature assistant runtime plus an HLNA-owned universal authorization broker, a separately verified OS-action layer, and an isolated coding workspace. This remains a hypothesis. No source selection or implementation is authorized by this note.


## 2026-11-29 clarification — performance matters more than package size

The user clarified that HLNA does **not** need to be small in installer size, disk footprint, or bundled dependency count, provided runtime performance does not suffer. Do not treat a large installer (including hundreds of MB) as a major negative by itself. Re-rank candidates on actual runtime behavior and capability:
- interactive latency and UI responsiveness;
- idle/background CPU and RAM use;
- model VRAM/RAM use and inference throughput;
- startup time and time-to-ready;
- screen capture/awareness and automation overhead, especially while gaming;
- indexing, memory, voice and scheduler resource use;
- concurrency and degradation under realistic workloads.

Package size, disk use and download time remain secondary convenience considerations, not architecture vetoes. Bundling runtimes or dependencies may be preferable if it improves fresh-install reliability and does not impose a meaningful runtime penalty. This clarification supersedes any earlier preference that treated lightweight installer size as a primary product requirement.


## Runtime performance research note

See [PERFORMANCE_AND_RUNTIME_PROFILE.md](PERFORMANCE_AND_RUNTIME_PROFILE.md) for source-level runtime observations, lazy-loading recommendations and the proposed benchmark protocol. Key rule: installer size is secondary; measure idle and active runtime costs. Keep voice, screen capture, OCR, embeddings, browser engines, connectors and coding sandboxes dormant until enabled/needed. The model runtime/inference backend and background scheduling are likely to matter more to user-perceived responsiveness than packaged dependency count.


## Desktop automation architecture research

See [DESKTOP_AUTOMATION_ADAPTER_AUDIT.md](DESKTOP_AUTOMATION_ADAPTER_AUDIT.md). The emerging design is one HLNA-owned typed action schema and deterministic broker, with native adapters: Windows UI Automation + Windows Graphics Capture; KDE Wayland XDG RemoteDesktop/ScreenCast portal + PipeWire; optional X11/XWayland support. lamco-portal (MIT OR Apache-2.0) is a promising Rust component for the Wayland path. OS-level portal consent is not a replacement for HLNA's per-action authorization. Native Wayland remains to be tested on CachyOS.


## Foundation integration and licensing assessment

See [INTEGRATION_EFFORT_AND_LICENSE_MATRIX.md](INTEGRATION_EFFORT_AND_LICENSE_MATRIX.md). Do not combine multiple complete assistant runtimes. Keep LaRuche and Sentient as the two leading whole-app routes for now: LaRuche has the strongest native Rust/Tauri feature breadth but needs a substantial security-core replacement; Sentient has the strongest approval/task architecture but needs genuine code sandboxing and Linux packaging validation. Conduit remains a security-shell reference. Direct AGPL code reuse is blocked pending a decision on HLNA's distribution license. No implementation or foundation selection is authorized.


## Cross-platform code execution isolation

See [SANDBOX_RUNTIME_RESEARCH.md](SANDBOX_RUNTIME_RESEARCH.md). Arapuca (Apache-2.0) is a promising Rust process-sandbox candidate with native Linux and Windows implementations and a C ABI for Python/Go integration. It is new and not approved; Windows AppContainer and CachyOS kernel/cgroup support need adversarial validation. Deno (without subprocess/FFI) and Pyodide/WebAssembly are narrower safe script options. HLNA must never silently fall back to host execution if isolation is unavailable. Code execution remains separate from ordinary chat and native typed OS actions.


### Foundation route update — sandbox dependency

Arapuca could reduce the platform-specific sandbox implementation work for either LaRuche or Sentient, but does not remove the need to fix their approval paths. The security broker must construct a fixed, least-privilege profile and reject execution if any required sandbox layer is unavailable. See INTEGRATION_EFFORT_AND_LICENSE_MATRIX.md and SANDBOX_RUNTIME_RESEARCH.md.


## Research update — broker and trust-boundary findings (29 November 2026)

The latest source audits are recorded in:
- [Approval broker reference audit](APPROVAL_BROKER_REFERENCE_AUDIT.md)
- [Plumbq runtime and Windows packaging audit](PLUMBQ_RUNTIME_AND_WINDOWS_PACKAGING_AUDIT.md)
- [Sentient policy and MCP trust audit](SENTIENT_POLICY_AND_MCP_TRUST_AUDIT.md)
- [Windows-first packaging comparison](WINDOWS_FIRST_FOUNDATION_PACKAGING_COMPARISON.md)

Sentient's policy architecture is now a major reference: lasting per-tool/app rules, read-only ceilings, task/time-scoped grants, exact held-call approvals, untrusted-content provenance, outbound/exfiltration gates and narrow MCP credentials. Its unattended task system has a secondary pause/approval path; swarm workers/subagents without a trusted approver refuse. AGPL-3.0-only remains a major source-reuse decision, and policy is distributed across multiple execution surfaces.

Plumbq remains the strongest newly reviewed Rust broker reference: shared in-process MCP execution, deterministic typed policy, approval lifecycle, cancellation and activity logging. Its permission model is domain-specific and its stdio file bridge is not a strong same-user process identity boundary.

LaRuche remains a promising whole-assistant candidate but cannot supply HLNA's security boundary unchanged: MCP registry dispatch bypasses its normal interactive permission path, and Ask mode can auto-allow tools declared Safe.

**No foundation is selected and no application source has been copied.** All implementation, build and release work remains planned for this single Assistant_v2 repository. Windows remains the first target, with CachyOS KDE Wayland support required later.


## Candidate research update — Moltis and IronClaw (29 November 2026)

A source-level audit of [Moltis](MOLTIS_AND_IRONCLAW_FOUNDATION_AUDIT.md) and [IronClaw](MOLTIS_AND_IRONCLAW_FOUNDATION_AUDIT.md) adds two serious Rust candidates.

Moltis has a broad personal-assistant runtime and separate GPUI desktop client, but the inspected release has no Windows desktop client. Its automatic sandbox can fall back to restricted-host or no isolation; do not adopt that behavior. IronClaw has a strong default-deny, exact-invocation capability architecture and Windows MSI, but no native desktop shell; its current Reborn sandbox crate says the production process-execution constructor is not wired.

Continue evaluating candidates before selection. The likely direction remains an HLNA-owned permission/capability broker, with reusable assistant runtime and desktop components selected independently. Windows packaging and a no-prerequisite desktop experience remain first priority; CachyOS KDE Wayland remains required later. No code copied and no foundation selected.


## Research update — Hermes Agent / Desktop (30 November 2026)

Hermes Agent / Desktop has been added as a high-priority Windows-first candidate. It offers a native Electron/React desktop backed by a broad shared runtime, local Ollama support, and a bundled Windows MSIX containing its Python/Node runtime and dependencies. The packaged MSIX requires Windows 11 22H2 or later; Windows 10 uses a more involved source installer. Current Linux desktop release publication is not established, so CachyOS remains a separate proof requirement.

The project's own security policy explicitly says OS-level isolation is the only security boundary against an adversarial LLM. Its default terminal backend is host execution; terminal-only sandboxing does not contain code execution, MCP subprocesses, plugins, hooks or skills. Whole-process wrapping requires Docker/Compose or NVIDIA OpenShell. Hermes's approval UX and unattended fail-closed behaviors are useful references, but its in-process approval heuristics must not become HLNA's security kernel.

**Planning consequence:** compare Hermes and LaRuche as Windows desktop/runtime candidates, while retaining an HLNA-owned capability broker and fail-closed sandbox strategy as independent requirements. Do not select or fork either before a packaging, resource, execution-route and license review. Detailed evidence: [HERMES_AGENT_DESKTOP_FOUNDATION_AUDIT.md](HERMES_AGENT_DESKTOP_FOUNDATION_AUDIT.md).

## 16. Full-feature ambition and adaptive resource management

The complete planned capability vision remains in scope. Do not remove voice, screen awareness, computer control, browser automation, adaptive learning, memory, MCP, agents, tasks, messaging, integrations, or scheduling solely to reduce idle resource use. The requirement is to make capabilities available without keeping every subsystem active simultaneously.

The preferred direction is one shared agent loop and provider/model scheduler, with optional capability workers activated on demand. A central resource coordinator should bound local inference concurrency, background work, process count, model loading, and optional subsystem lifetimes. Foreground responsiveness takes priority; background learning and maintenance must yield or pause.

Adaptive learning should be evidence-backed and inspectable: corrections become candidate lessons; preferences and user-model insights retain provenance and confidence; confirmed user information is protected from silent rewriting; repeated successful workflows can become reviewable skills. Prefer structured storage, deterministic retrieval, and occasional small-model calls over continuous LLM analysis or routine fine-tuning. Keep low-cost per-turn learning capture and deterministic correction detection available by default; defer LLM diagnosis, proposal drafting and held-out evaluation to quiet hours or explicit requests. Conversation-to-memory extraction and Dream Cycle are separate optional workloads. Use Low Power/Balanced/Full activity profiles that change concurrency, warm time and background schedules—not the user's access to features or the security guarantees.

Read [ADAPTIVE_LEARNING_AND_RESOURCE_ARCHITECTURE_AUDIT.md](ADAPTIVE_LEARNING_AND_RESOURCE_ARCHITECTURE_AUDIT.md) for the new candidate findings, Sentient/Thoth/Nova/Gecko assessment, learning design, lifecycle architecture, and hardware-fit criteria. The known 16 GB RAM / 4 GB VRAM reference laptop remains the practical baseline. No foundation has been selected and no source code has been copied.
