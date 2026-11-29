# Assistant_v2 — HLNA

**This is the one and only HLNA repository.** Plans, research, architecture, the complete application source, reused and modified upstream components, build tooling, dependencies, Windows and CachyOS installers, tests, releases, and future maintenance all live here. Do not create or use a separate HLNA application repository.

## Start here

1. [HLNA Master Plan](HLNA_MASTER_PLAN.md) — product vision, architecture, principles, and execution sequence.
2. [Foundation Comparison](FOUNDATION_COMPARISON.md) — current whole-app and runtime candidates, trade-offs, and evidence.
3. [Security and Permissions](SECURITY_AND_PERMISSIONS.md) — trust boundaries, capabilities, approvals, and audit requirements.
4. [Missions, Memory, and Skills](MISSIONS_MEMORY_AND_SKILLS.md) — long-running work, specialist agents, knowledge, and routines.
5. [Resource and Platform Plan](RESOURCE_AND_PLATFORM_PLAN.md) — Linux/Wayland, Windows, modest hardware, voice, screen awareness, and installers.
6. [Source Reuse Register](SOURCE_REUSE_REGISTER.md) — provenance, licenses, exact paths, and integration method.
7. [Architecture Decision Log](ARCHITECTURE_DECISIONS.md) — accepted decisions and open choices.
8. [Execution Roadmap](ROADMAP.md) — stages and exit criteria.
9. [Expanded Candidate Research Audit](CANDIDATE_EXPANSION_AUDIT.md) — whole-app candidates and source-level findings.
10. [Unattended Execution and Approval Audit](UNATTENDED_EXECUTION_AND_APPROVAL_AUDIT.md) — exact approval-path findings for LaRuche and Sentient.
11. [Row-Bot Foundation and Security Audit](ROW_BOT_FOUNDATION_AND_SECURITY_AUDIT.md) — active whole-assistant finalist, approval model, sandbox limits and resource unknowns.
12. [Lightweight Runtime and Adaptive Learning Audit](LIGHTWEIGHT_RUNTIME_AND_ADAPTIVE_LEARNING_CANDIDATE_AUDIT.md) — Athen, PicoClaw, Row-Bot, Sinapsis and DreamCycle.
13. [Row-Bot Adoption Plan](ROW_BOT_ADOPTION_PLAN.md) — conditional reuse plan and proof-of-fit gates; not yet selected.
14. [Adaptive Learning and Resource Architecture Audit](ADAPTIVE_LEARNING_AND_RESOURCE_ARCHITECTURE_AUDIT.md) — resource-aware learning and capability lifecycle design.
15. [BotPsy Small Agent Model Audit](BOTPSY_SMALL_AGENT_MODEL_AUDIT.md) — a 0.8B local tool-use specialist candidate; sensitive workflows excluded.
16. [Local Agent Model Comparison](LOCAL_AGENT_MODEL_COMPARISON.md) — Qwen3.5-2B, Toolcall-2B and BotPsy-0.8B trade-offs.

## Current direction

- Reuse-first, but evidence-led: reuse mature whole applications or components when they genuinely reduce work without inheriting unacceptable security, licensing, maintenance or platform problems.
- All previous technology preferences are revisable. Tauri/Electron, Rust/Go/Python, and every foundation candidate remain open to evidence.
- The expanded research set now includes Row-Bot, LaRuche, Sentient and Athen as whole-assistant candidates; PicoClaw as a possible lightweight Go agent backend; Conduit and Plumbq as approval/trust-boundary references; Operance as a typed action-layer reference; Touri as a coding-agent isolation reference; and OpenClaw as a gateway/channel reference. Hermes remains a feature and adaptive-agent reference, not an assumed runtime. No foundation has been selected.
- HLNA owns its identity, privacy posture, permissions, data ownership and final user experience.
- Local-first, local models by default, cloud opt-in, no telemetry.
- Windows is the first implementation and validation platform because CachyOS is temporarily unavailable; CachyOS/Linux remains a required target.
- Screen awareness is optional and off by default; Screenpipe is not a required dependency.

**Important:** The foundation has not been selected and no candidate code is integrated. See [CANDIDATE_EXPANSION_AUDIT.md](CANDIDATE_EXPANSION_AUDIT.md) for the current candidate evidence and [ROADMAP.md](ROADMAP.md) for the next gate.

See [HLNA_MASTER_PLAN.md](HLNA_MASTER_PLAN.md) for the authoritative product plan.


## Current work — 30 November 2026

Stage 1 source audit now places Row-Bot at the top of the whole-assistant shortlist, but only conditionally: it has a managed llama.cpp runtime, sophisticated learning and a strong localhost/API approval boundary, yet Agent Mode requires 32K context (the known 16K setup is Chat Only), its default startup enables several background schedulers, and its host shell/MCP/plugin processes still need OS isolation. We have documented a low-power adaptation and focused proof-of-fit gates. PicoClaw remains a lightweight Go backend reference; Athen is a stale native-shell alternative. No foundation is selected. See [Foundation Comparison](FOUNDATION_COMPARISON.md), [Row-Bot Audit](ROW_BOT_FOUNDATION_AND_SECURITY_AUDIT.md) and [Lightweight Runtime/Learning Audit](LIGHTWEIGHT_RUNTIME_AND_ADAPTIVE_LEARNING_CANDIDATE_AUDIT.md).


### Latest source-audit update (30 Nov 2026)

Row-Bot has the most complete feature set and strongest integrated approval UX in the current whole-app shortlist. Its localhost API is authenticated and policy-bound, unknown MCP effects are locked for approval, and unattended Ask actions refuse when nobody can approve. Its ordinary shell and MCP/plugin subprocesses still execute with host privileges; the Docker/Podman Developer sandbox is not a fresh-install solution. Its startup imports all channel adapters and starts several schedulers, so Low Power needs lazy activation. Agent Mode requires a fixed 32K context and a focused tool profile. No foundation is selected.


### Product optimization clarification (30 Nov 2026)

HLNA does not need to be small in installer or disk size. Runtime performance is the priority: responsiveness, idle resource use, inference speed, startup, background workload overhead and gaming impact. Treat installer size as a secondary convenience metric, not a reason to reject a stronger foundation. Row-Bot's 434 MB Windows package is therefore not disqualifying; its actual idle/active resource profile remains unmeasured.


### Runtime performance profile

Added [PERFORMANCE_AND_RUNTIME_PROFILE.md](PERFORMANCE_AND_RUNTIME_PROFILE.md), which compares the inspected process architectures and background activity in LaRuche, Sentient, Conduit, Pan-Agent and JARVIS. It also defines a repeatable benchmark protocol. No candidate has yet been measured on the target hardware, so architecture observations are not misrepresented as performance benchmarks.


### Desktop automation adapter research

Added [DESKTOP_AUTOMATION_ADAPTER_AUDIT.md](DESKTOP_AUTOMATION_ADAPTER_AUDIT.md). A shared typed action contract with OS-native adapters now looks viable: Windows UI Automation + consented Windows Graphics Capture, and KDE Wayland XDG RemoteDesktop/ScreenCast portals through PipeWire. The MIT/Apache-licensed Rust crate lamco-portal is a promising Linux adapter candidate. This is not yet tested on CachyOS and does not change the foundation decision.


### Integration effort and licensing matrix

Added [INTEGRATION_EFFORT_AND_LICENSE_MATRIX.md](INTEGRATION_EFFORT_AND_LICENSE_MATRIX.md). It compares the work needed to adapt LaRuche, Sentient, Conduit, Pan-Agent and JARVIS, and records their license implications. The current recommendation is to choose one whole-app runtime, then add narrowly scoped libraries/adapters—not merge multiple complete assistant applications. No foundation has been selected.


### Cross-platform code-sandbox research

Added [SANDBOX_RUNTIME_RESEARCH.md](SANDBOX_RUNTIME_RESEARCH.md). Arapuca is a new Apache-2.0 Rust process-sandbox candidate with Linux Landlock/seccomp/cgroups/network namespaces and Windows AppContainer/Job Objects. It may solve the Docker-prerequisite problem for untrusted code, but its 0.2.x maturity and Windows end-to-end test coverage need validation. Deno and Pyodide are also recorded as narrower safe scripting options.


### Sandbox route update

Arapuca may let either LaRuche or Sentient run untrusted code in a native Windows/Linux sandbox without Docker being installed. The sandbox does not replace the permission broker, and the project is too new to trust without Windows AppContainer and CachyOS integration tests. See SANDBOX_RUNTIME_RESEARCH.md and the updated integration matrix.
