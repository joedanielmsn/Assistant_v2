# Assistant_v2 — HLNA

**This is the one and only HLNA repository.** Plans, research, architecture, the complete application source, reused and modified upstream components, build tooling, dependencies, Windows and CachyOS installers, tests, releases, and future maintenance all live here. Do not create or use a separate HLNA application repository.

## Start here

- [Repository structure](docs/README.md) — where all project work belongs.
- [Next work session plan](docs/planning/NEXT_SESSION_PLAN.md) — ordered tasks for the next session.

1. [HLNA Master Plan](docs/planning/HLNA_MASTER_PLAN.md) — product vision, architecture, principles, and execution sequence.
2. [Foundation Comparison](docs/research/foundations/FOUNDATION_COMPARISON.md) — current whole-app and runtime candidates, trade-offs, and evidence.
3. [Security and Permissions](docs/architecture/SECURITY_AND_PERMISSIONS.md) — trust boundaries, capabilities, approvals, and audit requirements.
4. [Missions, Memory, and Skills](docs/architecture/MISSIONS_MEMORY_AND_SKILLS.md) — long-running work, specialist agents, knowledge, and routines.
5. [Resource and Platform Plan](docs/architecture/RESOURCE_AND_PLATFORM_PLAN.md) — Linux/Wayland, Windows, modest hardware, voice, screen awareness, and installers.
6. [Source Reuse Register](docs/governance/SOURCE_REUSE_REGISTER.md) — provenance, licenses, exact paths, and integration method.
7. [Architecture Decision Log](docs/architecture/ARCHITECTURE_DECISIONS.md) — accepted decisions and open choices.
8. [Execution Roadmap](docs/planning/ROADMAP.md) — stages and exit criteria.
9. [Expanded Candidate Research Audit](docs/research/candidates/CANDIDATE_EXPANSION_AUDIT.md) — whole-app candidates and source-level findings.
10. [Unattended Execution and Approval Audit](docs/research/candidates/UNATTENDED_EXECUTION_AND_APPROVAL_AUDIT.md) — exact approval-path findings for LaRuche and Sentient.
11. [Row-Bot Foundation and Security Audit](docs/research/foundations/ROW_BOT_FOUNDATION_AND_SECURITY_AUDIT.md) — active whole-assistant finalist, approval model, sandbox limits and resource unknowns.
12. [Lightweight Runtime and Adaptive Learning Audit](docs/research/candidates/LIGHTWEIGHT_RUNTIME_AND_ADAPTIVE_LEARNING_CANDIDATE_AUDIT.md) — Athen, PicoClaw, Row-Bot, Sinapsis and DreamCycle.
13. [Row-Bot Adoption Plan](docs/research/foundations/ROW_BOT_ADOPTION_PLAN.md) — approved staged adoption plan and Windows-first proof-of-fit gates.
14. [Adaptive Learning and Resource Architecture Audit](docs/architecture/ADAPTIVE_LEARNING_AND_RESOURCE_ARCHITECTURE_AUDIT.md) — resource-aware learning and capability lifecycle design.
15. [BotPsy Small Agent Model Audit](docs/research/candidates/BOTPSY_SMALL_AGENT_MODEL_AUDIT.md) — a 0.8B local tool-use specialist candidate; sensitive workflows excluded.
16. [Local Agent Model Comparison](docs/research/candidates/LOCAL_AGENT_MODEL_COMPARISON.md) — Qwen3.5-2B, Toolcall-2B and BotPsy-0.8B trade-offs.
17. [Final Foundation and Implementation Blueprint](docs/planning/FINAL_FOUNDATION_AND_IMPLEMENTATION_BLUEPRINT.md) — Row-Bot adoption direction, reuse boundaries, required replacements, privacy/security policy, resource profiles, packaging and roadmap.
18. [Licensing Policy](docs/governance/LICENSING_POLICY.md) — HLNA's Apache-2.0 decision and third-party compliance rules.
19. [Row-Bot v5.4.0 Source Audit](docs/research/foundations/ROW_BOT_V5_4_0_SOURCE_AUDIT.md) — pinned upstream commit, exact release notices, telemetry findings and remaining adoption gates.
20. [Windows Development Setup](docs/development/WINDOWS_DEVELOPMENT_SETUP.md) — current Windows-only toolchain, preflight checks and focused proof-of-fit.
21. [Row-Bot Startup and Resource Audit](docs/research/foundations/ROW_BOT_STARTUP_AND_RESOURCE_AUDIT.md) — pinned startup inventory, Low Power lifecycle plan and Windows measurement protocol.
22. [Dependency Licence Inventory Tool](scripts/audit_dependency_licenses.py) — standard-library scanner for uv/npm lockfiles and installed Python licence metadata.


23. [Row-Bot Windows Payload and Licence Audit](docs/research/foundations/ROW_BOT_WINDOWS_PAYLOAD_AND_LICENSE_AUDIT.md) — installer payload, dependencies, native libraries, models, fonts, assets and remaining compliance gates.
24. [Row-Bot Source Adoption Runbook](docs/research/foundations/ROW_BOT_SOURCE_ADOPTION_RUNBOOK.md) — gated Git subtree import, provenance, notices, HLNA patch layers and upstream updates.

## Current direction

- Reuse-first, but evidence-led: reuse mature whole applications or components when they genuinely reduce work without inheriting unacceptable security, licensing, maintenance or platform problems.
- All previous technology preferences are revisable. Tauri/Electron, Rust/Go/Python, and every foundation candidate remain open to evidence.
- The user has approved Row-Bot v5.4.0 as the foundation direction, subject to staged proof-of-fit and source verification. The user currently has access only to Windows; all immediate development and validation must therefore be Windows-based. CachyOS/Linux remains a future target, not a current test environment. LaRuche remains a fallback if a blocking issue is found. Other projects remain focused references, not additional foundations.
- HLNA owns its identity, privacy posture, permissions, data ownership and final user experience.
- Local-first, local models by default, cloud opt-in, no telemetry.
- Windows is the first implementation and validation platform because CachyOS is temporarily unavailable; CachyOS/Linux remains a required target.
- Screen awareness is optional and off by default; Screenpipe is not a required dependency.

**Current status:** Row-Bot v5.4.0 is the user-approved foundation direction. HLNA's project licence is Apache-2.0. The exact upstream v5.4.0 commit is pinned as an audit-only Git submodule at `upstream/row-bot`; no Row-Bot code has been copied or modified in HLNA's application tree. The release LICENSE and NOTICE are verified. Remaining gates are the Python dependency/asset/installer audit, removal of install-count telemetry, replacement of CUA Driver, startup/resource adaptation, and focused Windows proof-of-fit before product integration. The Windows build toolchain is not the same as the end-user prerequisites: Row-Bot's installer build script requires Visual Studio C++ Build Tools, Inno Setup, Node 24.15.0 and Python 3.13.2, while its prebuilt installer bundles Python and does not require Node or Python from the end user. See [FINAL_FOUNDATION_AND_IMPLEMENTATION_BLUEPRINT.md](docs/planning/FINAL_FOUNDATION_AND_IMPLEMENTATION_BLUEPRINT.md), [LICENSING_POLICY.md](docs/governance/LICENSING_POLICY.md), [ROW_BOT_V5_4_0_SOURCE_AUDIT.md](docs/research/foundations/ROW_BOT_V5_4_0_SOURCE_AUDIT.md), and [WINDOWS_DEVELOPMENT_SETUP.md](docs/development/WINDOWS_DEVELOPMENT_SETUP.md).

See [HLNA_MASTER_PLAN.md](docs/planning/HLNA_MASTER_PLAN.md) for the authoritative product plan.


## Current work — 30 November 2026

Row-Bot v5.4.0 is the approved foundation direction, subject to proof-of-fit. Its Learning system matches the adaptive-learning goal, but HLNA must remove install-stat telemetry, replace CUA Driver, reduce background services, harden host execution and replace desktop automation. The Windows installer is about 434 MB and bundles Python; a WebView2 preflight is required for clean Windows installs. Agent Mode's 32K context requirement must be measured against the hardware actually available when model testing resumes. See the [Final Foundation Blueprint](docs/planning/FINAL_FOUNDATION_AND_IMPLEMENTATION_BLUEPRINT.md).


### Latest source-audit update (30 Nov 2026)

Row-Bot has the most complete feature set and strongest integrated approval UX in the current whole-app shortlist. Its localhost API is authenticated and policy-bound, unknown MCP effects are locked for approval, and unattended Ask actions refuse when nobody can approve. Its ordinary shell and MCP/plugin subprocesses still execute with host privileges; the Docker/Podman Developer sandbox is not a fresh-install solution. Its startup imports all channel adapters and starts several schedulers, so Low Power needs lazy activation. Agent Mode requires a fixed 32K context and a focused tool profile. Row-Bot has been selected by the user as the foundation direction; no application source has been copied yet.


### Product optimization clarification (30 Nov 2026)

HLNA does not need to be small in installer or disk size. Runtime performance is the priority: responsiveness, idle resource use, inference speed, startup, background workload overhead and gaming impact. Treat installer size as a secondary convenience metric, not a reason to reject a stronger foundation. Row-Bot's 434 MB Windows package is therefore not disqualifying; its actual idle/active resource profile remains unmeasured.


### Runtime performance profile

Added [PERFORMANCE_AND_RUNTIME_PROFILE.md](docs/architecture/PERFORMANCE_AND_RUNTIME_PROFILE.md), which compares the inspected process architectures and background activity in LaRuche, Sentient, Conduit, Pan-Agent and JARVIS. It also defines a repeatable benchmark protocol. No candidate has yet been measured on the target hardware, so architecture observations are not misrepresented as performance benchmarks.


### Desktop automation adapter research

Added [DESKTOP_AUTOMATION_ADAPTER_AUDIT.md](docs/research/integrations/DESKTOP_AUTOMATION_ADAPTER_AUDIT.md). A shared typed action contract with OS-native adapters now looks viable: Windows UI Automation + consented Windows Graphics Capture, and KDE Wayland XDG RemoteDesktop/ScreenCast portals through PipeWire. The MIT/Apache-licensed Rust crate lamco-portal is a promising Linux adapter candidate. This is not yet tested on CachyOS and does not change the foundation decision.


### Integration effort and licensing matrix

Added [INTEGRATION_EFFORT_AND_LICENSE_MATRIX.md](docs/research/integrations/INTEGRATION_EFFORT_AND_LICENSE_MATRIX.md). It compares the work needed to adapt LaRuche, Sentient, Conduit, Pan-Agent and JARVIS, and records their license implications. The selected direction is Row-Bot v5.4.0 as one whole-app runtime, then narrowly scoped adapters—not merging complete assistants. Adoption remains subject to exact-source verification and proof-of-fit.


### Cross-platform code-sandbox research

Added [SANDBOX_RUNTIME_RESEARCH.md](docs/research/integrations/SANDBOX_RUNTIME_RESEARCH.md). Arapuca is a new Apache-2.0 Rust process-sandbox candidate with Linux Landlock/seccomp/cgroups/network namespaces and Windows AppContainer/Job Objects. It may solve the Docker-prerequisite problem for untrusted code, but its 0.2.x maturity and Windows end-to-end test coverage need validation. Deno and Pyodide are also recorded as narrower safe scripting options.


### Sandbox route update

Arapuca may let either LaRuche or Sentient run untrusted code in a native Windows/Linux sandbox without Docker being installed. The sandbox does not replace the permission broker, and the project is too new to trust without Windows AppContainer and CachyOS integration tests. See SANDBOX_RUNTIME_RESEARCH.md and the updated integration matrix.


### Final foundation recommendation — 30 November 2026

The planning review is consolidated. Row-Bot v5.4.0 is the user-approved whole-app foundation direction; LaRuche v1.7.0 remains the fallback if proof-of-fit reveals a blocker. HLNA's project licence is Apache-2.0. The final blueprint records reuse boundaries, mandatory security and telemetry replacements, Low Power/Balanced/Full profiles, model and packaging constraints, and the staged adoption sequence. No application source has been copied. Exact upstream tag/commit contents, dependency licences, NOTICE obligations and packaged assets must still be verified before import. See LICENSING_POLICY.md.


### Current environment note — 30 November 2026

The user is working from a brand-new Windows-only environment and cannot access the previous CachyOS machine. All immediate source setup, build work and proof-of-fit must use Windows. Do not request Linux commands or assume the old CachyOS toolchain is available. Keep Linux support in the architecture and schedule real CachyOS validation for when access returns.


### Windows payload and adoption review — 30 November 2026

The pinned v5.4.0 Windows installer is a self-contained per-user Inno Setup package with embedded Python and locked packages; its source-build toolchain requires MSVC C++ Build Tools, Inno Setup, Node 24.15.0 and Python 3.13.2 with Tcl/Tk. The upstream payload uses an all-extras dependency export and contains optional feature groups, native wheels and separately downloaded browser/model assets. The 306-record Python lock still requires exact per-package and native-library licence reconciliation; fonts, sounds, icons, bundled skills and model/data assets also need provenance mapping. The Windows payload and licence audit is recorded in [ROW_BOT_WINDOWS_PAYLOAD_AND_LICENSE_AUDIT.md](docs/research/foundations/ROW_BOT_WINDOWS_PAYLOAD_AND_LICENSE_AUDIT.md).

A controlled Git subtree adoption and upstream update procedure is now documented in [ROW_BOT_SOURCE_ADOPTION_RUNBOOK.md](docs/research/foundations/ROW_BOT_SOURCE_ADOPTION_RUNBOOK.md). Import remains blocked until licensing, telemetry/CUA replacement, permission enforcement and the focused Windows proof-of-fit are complete. The roadmap and next-session plan have been updated accordingly.
