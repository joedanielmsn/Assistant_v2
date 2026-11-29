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

## Current direction

- Reuse-first, but evidence-led: reuse mature whole applications or components when they genuinely reduce work without inheriting unacceptable security, licensing, maintenance or platform problems.
- All previous technology preferences are revisable. Tauri/Electron, Rust/Go/Python, and every foundation candidate remain open to evidence.
- The expanded research set now includes LaRuche, Sentient, Conduit, JARVIS, Dodaios and Goose as whole-app candidates; Operance as a Wayland action-layer reference; Touri as a coding-agent isolation reference; and OpenClaw as a gateway/channel reference. Leon, Proactive Agent, Ambient, xopc, Thoth, SenClaw, Nekko Agent and zanto remain selective/exploratory references. No foundation has been selected.
- HLNA owns its identity, privacy posture, permissions, data ownership and final user experience.
- Local-first, local models by default, cloud opt-in, no telemetry.
- Windows is the first implementation and validation platform because CachyOS is temporarily unavailable; CachyOS/Linux remains a required target.
- Screen awareness is optional and off by default; Screenpipe is not a required dependency.

**Important:** The foundation has not been selected and no candidate code is integrated. See [CANDIDATE_EXPANSION_AUDIT.md](CANDIDATE_EXPANSION_AUDIT.md) for the current candidate evidence and [ROADMAP.md](ROADMAP.md) for the next gate.

See [HLNA_MASTER_PLAN.md](HLNA_MASTER_PLAN.md) for the authoritative product plan.


## Current work — 29 November 2026

Stage 1 source audit has broadened and narrowed the decision in parallel: LaRuche is now a serious Tauri/Rust candidate, but its MCP/CLI paths bypass chat approvals. The See [Initial Source Audit](INITIAL_SOURCE_AUDIT.md) and [Foundation Comparison](FOUNDATION_COMPARISON.md) for the latest findings. The next step is to finish the focused source/security and packaging comparison before selecting one foundation. Once selected, implementation and all build/release work happen in this same repository.


### Latest source-audit update (29 Nov 2026)

The latest audit has materially changed the security comparison. LaRuche remains the lightest complete Rust assistant but needs its approval core replaced. Sentient has the strongest approval model but its default code execution falls back to an unsandboxed local process. Conduit has the strongest desktop trust boundary and Windows workflow confinement but is not a complete personal assistant. No foundation is selected; see the latest sections of the comparison and candidate audit.


### Product optimization clarification (29 Nov 2026)

HLNA does not need to be small in installer or disk size. Runtime performance is the priority: responsiveness, idle resource use, inference speed, startup, background workload overhead and gaming impact. Treat installer size as a secondary convenience metric, not a reason to reject a stronger foundation.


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
