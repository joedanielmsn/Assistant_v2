# HLNA v3 — Execution Roadmap and Exit Criteria

## Stage 0 — Planning baseline
**Work:** Maintain master plan, foundation comparison, source register, security architecture, mission/memory design, and platform/resource plan.  
**Exit:** Decisions and unresolved questions are documented.

## Stage 1 — Source and license audit
**Work:** Compare Goose Desktop, Goose/oi-kit in Tauri, selected Pan-Agent Windows automation components, and Interpreter Workstation as a policy reference. Verify exact revisions, licenses, Windows build/release path, telemetry-free configuration, approval defaults, MCP tool integration, and package size.  
**Exit:** A chosen foundation and fallback have evidence, exact provenance, integration boundaries, and known limitations. The decision must explicitly resolve Electron Goose Desktop versus Tauri + oi-kit.

## Stage 2 — Minimal proof of fit
**Work:** On the target Linux environment, connect a local Ollama model, chat, call one harmless tool, enforce exact approval, cancel work, persist/reopen a session, and demonstrate a packaging path.  
**Exit:** Highest-risk assumptions are proven. No full feature build during this stage.

## Stage 3 — HLNA core experience
**Work:** Branding, onboarding, provider configuration, local data root, conversation persistence, process lifecycle, cancellation, error handling, and activity state.  
**Exit:** Branded local assistant works.

## Stage 4 — Trust and tools
**Work:** Policy engine, permission center, action journal, safe tools, MCP/native adapters, revoke/stop controls.  
**Exit:** Tool execution is bounded and reviewable.

## Stage 5 — Missions, memory, skills
**Work:** Durable mission model, recovery, user-approved memory, retrieval, bounded specialist delegation, reviewed skills.  
**Exit:** Multi-step work is visible and recoverable without permission escalation.

## Stage 6 — Browser and computer use
**Work:** Select one browser engine; implement untrusted-content boundaries, sensitive-action approval, and platform capability detection.  
**Exit:** Supported workflows operate within clear permissions and platform limits.

## Stage 7 — Optional voice and screen context
**Work:** Push-to-talk local voice; evaluate screen awareness independently with explicit controls and performance measurement.  
**Exit:** Optional features are not required for basic chat and can be disabled cleanly.

## Stage 8 — Installers and release
**Work:** Linux and Windows installers; bundle/provision runtime dependencies; validate fresh install, upgrade, uninstall, data retention, and recovery.  
**Exit:** Non-developers can install on supported fresh systems.

## Stage 9 — Refinement
**Work:** Design, accessibility, performance, personality, provider routing, and evidence-based component replacement.  
**Exit:** Agreed product requirements are met.

## User-effort constraints
- Assistant should do most research, planning, and implementation.
- Use VS Code and a guided workflow.
- Prefer free development tools and services.
- Minimize progress pings; report at major decisions or completed deliverables.
- Consolidate any required terminal actions into one understandable batch.
- Avoid repeated manual testing when upstream automation and focused integration checks can establish confidence.


## Candidate research update — 29 November 2026

Stage 1 is broadened. It must compare Sentient, Conduit, Personal Jarvis/Dodaios, Goose Desktop, Goose oi-kit and the relevant selective sources (Monaw, Pan-Agent, NOVA, Interpreter Workstation). The previous Goose/Pan-Agent blend is not a default plan and may be replaced entirely.

The Stage 1 exit gate now requires evidence for:
- one complete app or runtime with the lowest practical integration burden;
- real source-level permission/default-deny and execution-isolation behavior;
- local Ollama performance on small models and the known 4 GB GPU / 16 GB RAM class of hardware;
- Windows installer size, signing/provenance and fresh-install experience;
- CachyOS/Linux packaging and explicit native Wayland capability boundaries;
- licenses for the exact code, submodules, bundled assets and copied components;
- a credible route to remove telemetry and preserve local-first behavior.

The next proof must compare candidates using the same small set of tests. No foundation is selected by the expanded audit. HLNA_v3 remains untouched until the evidence-backed selection.


## LaRuche and second-wave research gate — 29 November 2026

Add LaRuche as a serious whole-app candidate alongside Sentient, Conduit, Dodaios and Goose. Its tiny measured installers, Tauri/Rust core and Windows computer control are strong, but source audit found an approval-broker bypass through MCP/CLI, model-based auto-approval, permissive unattended defaults, broad pattern grants and unisolated host execution. It cannot be adopted unchanged.

Before any selection, compare whether it is cheaper and safer to:
1. fork LaRuche and replace all dispatch paths with a universal HLNA capability broker;
2. fork Conduit and add native Windows computer control;
3. use Sentient as the personal-assistant core with a required real sandbox; or
4. adapt a mature broad assistant such as Dodaios while removing default-on screen capture and heavy coding-orchestrator parts.

The proof-of-fit must include a direct call-path test for every entry point, not only the chat UI. Every tool must be denied by default unless its policy explicitly permits it. An approval must be bound to exact arguments and target, and no model judgment may substitute for human approval of consequential actions.


LaRuche's current Linux computer-control build is X11-only: enigo's Wayland/libei features are not enabled, and XCap Wayland capture is incomplete. Native KDE Wayland support is a separate engineering gate; do not count Linux PC control as complete based on the existence of a Linux installer.


## Third-wave candidate findings — 29 November 2026

JARVIS (Spidey007-Arch) is a strong Windows-first personal-assistant UX and product reference, but no installer/Linux support and its keyboard/browser action permission map has gaps. Operance is a promising focused KDE Wayland typed-action adapter, but Fedora is the only verified target, Windows is a scaffold and MCP can call confirm_pending to execute its own pending plan. Touri is a useful isolated coding-agent workspace reference (rootless containers, per-thread MCP tokens, single-use file grants), not a general assistant. These are now documented in CANDIDATE_EXPANSION_AUDIT.md.

Next research should compare hybrid architecture economics: one assistant foundation plus a separately tested OS-action adapter, rather than forcing a single repo to provide both Windows and native Wayland automation. Continue checking every alternate action entry point and exact tagged-release source. No foundation selection yet.


Fourth-wave research adds OpenClaw (gateway/channel reference; telemetry and sandbox defaults conflict), Leon 2.0 (warm product UX reference; desktop not released), Proactive Agent (local voice/proactivity but model/resource-heavy and license not verified), Ambient (interesting Rust/Tauri model stack but no root license/release and stale), and cedricziel/assistant (small Rust Ollama/skills runtime). See CANDIDATE_EXPANSION_AUDIT.md. No foundation selection yet.


## Fifth-wave deep audit and next research steps — 29 November 2026

The deep source audit changed the relative safety assessment:
- Sentient's approval model is strongest, but its default auto code backend falls back to a normal user process without filesystem/network isolation; Windows installer is unsigned and Linux installers are not yet available.
- LaRuche remains the smallest complete Rust assistant, but current code allows an auxiliary LLM judge to authorize actions, defaults unknown tools to Safe, and permits unresolved unattended approvals by default unless strict approval is enabled. Replacing its security core is mandatory.
- Conduit has a stronger Rust trust boundary, fail-closed MCP consent and Windows workflow confinement, but is a workspace rather than a full assistant and confinement has known limitations.

Next: evaluate integration cost for (A) LaRuche runtime + new broker, (B) Sentient runtime + safe execution backend + new desktop distribution, and (C) Conduit shell/trust boundary + assistant runtime + OS adapters. Check license compliance, fresh-install packaging, resource use on target hardware, and native Wayland. Do not select or copy source until one route wins on total engineering and maintenance cost, not feature count.


## Updated candidate evaluation criteria — 29 November 2026

Installer size is no longer a major optimization target. The user's requirement is that HLNA should not take a performance hit during use. Evaluate package size as a secondary convenience factor only. Prioritize measured or credible runtime performance: idle CPU/RAM, startup, UI and action latency, local inference VRAM/RAM and throughput, background voice/indexing/screen-awareness costs, gaming impact, and concurrent tasks. A larger bundled application/runtime is acceptable if it improves fresh-install reliability without materially degrading runtime performance.


## Runtime-performance research milestone — 29 November 2026

Created `PERFORMANCE_AND_RUNTIME_PROFILE.md` after inspecting process manifests and runtime code paths for LaRuche, Sentient, Conduit, Pan-Agent and JARVIS. The note distinguishes installed footprint from always-running processes and documents background timers, lazy voice loading, metrics polling and optional indexing. It defines a fair benchmark protocol for Windows first and CachyOS later. No candidate has been called faster without measurements. Next: cost the hybrid integrations and create a reproducible benchmark harness/measurement checklist; continue security audit and licensing review before any foundation choice.


## Desktop automation portability milestone — 29 November 2026

Created DESKTOP_AUTOMATION_ADAPTER_AUDIT.md. The proposed architecture is one typed HLNA action contract and deterministic permission broker, with platform-native execution:
- Windows UI Automation for semantic element operations; Windows Graphics Capture for explicitly consented visual capture.
- KDE Wayland XDG RemoteDesktop/ScreenCast portals with PipeWire; lamco-portal is a promising MIT/Apache Rust integration library.
- Optional X11/XWayland backend.
The computer-use-rs crate is not sufficient alone for native Wayland (docs state no Wayland screenshots and synthetic input only to X11/XWayland). Next proof: inspect lamco-portal tests/release maturity, validate exact KDE portal/PipeWire compatibility, and audit Windows UIA edge cases. No implementation or foundation selection yet.


### Wayland adapter validation caveats (29 Nov 2026)
The deeper lamco-portal audit found that its defaults request persistent permissions plus keyboard/pointer and monitor/window access. HLNA must override to least privilege: visual-only ScreenCast without input, separate opt-in control/clipboard, application-lifetime permission persistence by default, and session teardown on pause/stop. Portal live integration tests are ignored in CI, so source/CI review is not enough; validate the actual KDE portal and PipeWire behavior on CachyOS. A recent PipeWire threading fix confirms this path needs runtime profiling, not just API integration.


## Integration effort and license milestone — 29 November 2026

Created INTEGRATION_EFFORT_AND_LICENSE_MATRIX.md. The current direction is one assistant runtime plus HLNA-owned security broker and native adapters, not a merge of multiple whole applications. Keep LaRuche and Sentient as leading whole-app routes pending deeper coupling analysis. Conduit remains a security-shell reference. Need resolve HLNA distribution license before any AGPL source reuse; no code has been copied. Next: map all LaRuche/Sentient authorization entry points and measure the amount of security code that must be replaced, then make a concise final comparison for the user.


## Cross-platform sandbox research milestone — 29 November 2026

Created SANDBOX_RUNTIME_RESEARCH.md. Arapuca is a promising Apache-2.0 Rust sandbox for native process isolation on Windows and Linux, with a C ABI and fail-closed behavior. It could remove the Docker prerequisite for model-written code, but is new (0.2.x), Windows AppContainer needs real end-to-end testing, and CachyOS cgroups/user namespaces must be verified. Deno and Pyodide offer narrower safe script runtimes. Next: independently audit Arapuca's Windows cleanup/failure paths and profile defaults, then compare integration effort for Rust and Python assistant bases. Never silently fall back to host execution.


### Foundation route update — sandbox

Added Arapuca to the comparison: direct Rust integration for LaRuche; C ABI or a Rust helper for Sentient. It can reduce sandbox work but not approval-broker work. The candidate remains unapproved pending Windows AppContainer tests and CachyOS kernel/cgroup validation.
