# HLNA v3 — Expanded Candidate Research Audit

**Date:** 29 November 2026  
**Status:** Research only — no foundation selected, no application code copied.

This audit broadens the foundation search. Existing technology and shell preferences are explicitly revisable. The objective is the best practical HLNA product, not preservation of an earlier architecture.

## Executive finding

The earlier Goose-first direction is no longer sufficient as a conclusion. New candidates reveal stronger personal-assistant feature coverage and a credible Tauri/Rust product base. Advance Sentient, Personal Jarvis/Dodaios, Conduit, Goose Desktop/oi-kit, and Monaw into source-level comparison. Keep Pan-Agent, NOVA and Interpreter Workstation as selective references unless deeper inspection changes their status.

Do not combine multiple agent loops. HLNA should end up with one primary execution engine, one policy enforcement boundary, one canonical memory store, and one primary browser/computer-use strategy.

## Candidate assessments

### 1. Sentient — strongest newly discovered personal-assistant architecture
Repository: https://github.com/existence-master/sentient  
License: AGPL-3.0  
Status: v3 alpha; source-built Windows installer, prebuilt signed downloads not yet available in the inspected README.

Strengths:
- One reusable agent loop powers chat, tasks, helpers/subagents, proactive context gathering, and voice.
- Long-running and scheduled tasks, event triggers, task checkpointing, steering, retries, structured results and notifications.
- User-editable memory model, fact memory, episodic summaries, memory consolidation, skill proposals/review, and profile upkeep.
- Local Ollama/LM Studio support and role-specific models (primary, fast, planner, executor, embedding, vision, voice).
- SQLite/FTS5/vector store, OS keychain secrets, local-first operation and no telemetry.
- Explicit tool risk functions, policy refusals, approvals, per-app/tool rules, exact sensitive-action confirmation, and a global stop mechanism.
- Browser automation with risk heuristics; browser does not type passwords, payment-card values or one-time codes.
- Verification records end-to-end Windows 11 tests on 15 GB RAM and an RTX 4060 8 GB, including local Ollama Qwen3 8B, task approvals, memory, browser, subagents, voice and sandbox flows.

Limitations:
- Alpha status and no prebuilt signed Windows release at the time inspected.
- Electron + React desktop, Python/FastAPI engine, LiteLLM, SQLite/sqlite-vec. This differs from the previously preferred Rust/Tauri direction and may have a larger runtime footprint.
- The real-PC verification machine (RTX 4060 8 GB / 15 GB RAM) is stronger than the user's known CachyOS laptop (RTX 3050 4 GB / 16 GB RAM). Small-model performance and resource consumption must be independently evaluated; do not infer it will run smoothly on the target machine.
- AGPL-3.0 is a major distribution decision: a modified derivative distributed to users must comply with AGPL source-sharing obligations. Review all third-party component licenses separately.
- Windows installer can be built, but published signed downloads are described as forthcoming; packaging/signing readiness is not proven.
- Source review is still required for actual isolation guarantees, especially code execution, terminal, browser and integration plugins.

Provisional role: leading feature-complete personal-assistant reference and possible whole-app foundation. It deserves the same proof-of-fit as Goose, not automatic selection.

### 2. Personal Jarvis / Dodaios — broad assistant workflow and feature reference
Repository: https://github.com/Dodaios/Dodaios  
License: current repository README reports Apache-2.0; releases through 1.6.0 retain MIT. Confirm exact file/component licensing before reuse.

Strengths:
- Broad assistant product: voice/chat, computer use, browser, MCP/plugins, persistent specialist agents, background missions, bounded delegation, memory/wiki, routines and coding-agent handoff.
- Current README documents risk policy labels (safe, monitor, ask, block) and action/run history.
- Windows/macOS/Linux app distribution; local models include Ollama and OpenAI-compatible local servers.
- Computer-use documentation describes Windows, macOS and Linux X11 backends, action verification, approvals and serialized desktop control.

Limitations:
- Wayland and headless sessions refuse screen control; Linux computer use is X11, not native Wayland.
- Local models and voice are optional; some capabilities depend on external providers and integrations.
- It may be more practical as a feature/source reference than a base until its build, dependencies, resource use, data boundaries and full policy path are audited.

Provisional role: strong whole-app candidate and feature reference; source audit required.

### 3. Conduit — strongest newly discovered Tauri/Rust product base
Repository: https://github.com/runningpixels/conduit  
License: AGPL-3.0-only (commercial licensing also described by maintainers).  
Status: v1.0.0-rc.40 at inspection; unsigned OS installers.

Strengths:
- Tauri + Rust + React/TypeScript; substantial repository and active release-candidate development.
- Local providers including Ollama and LM Studio; explicit Local-only mode that refuses cloud model calls.
- Rust-side keychain handling; renderer does not see API keys; local SQLite persistence and optional encryption at rest.
- MCP connector runtime with consent and supervision.
- Multi-round agent loop, helpers/subagents, task scheduling, durable workflows, resumable runs, approval inbox and action-specific approval.
- Computer-use feature is off by default; Windows commands are confined to a user-selected folder and file changes are shown as diffs.
- Windows/Linux webview policy blocks certain local-network WebRTC behavior; the documented macOS caveat must be retained if reused.

Limitations:
- Release candidate and unsigned installers; first launch may show SmartScreen/Gatekeeper warnings.
- AGPL-3.0-only plus a CLA/commercial licensing model requires legal/license review before adopting code.
- Current computer use is primarily command/file work within a chosen folder, not full desktop mouse/keyboard control.
- Windows sandbox behavior and Linux packaging need source-level proof; documented folder confinement on Windows is not an equivalent guarantee across every platform.
- Product focus is an AI workspace and workflow builder, not yet the complete Helena-style proactive personal assistant.

Provisional role: serious Tauri/Rust foundation candidate; also a source for workflows, local-only controls, MCP consent, approval inbox and UI patterns.

### 4. Goose Desktop / oi-kit — still a strong agent-runtime candidate
Repository: https://github.com/block/goose  
License: Apache-2.0  
Whole-app release inspected earlier: v1.61.1, Windows installer approximately 155.9 MiB.

Strengths:
- Rust agent backend, React desktop UI, MCP extensions, broad model providers, Ollama/local inference.
- Mature extension ecosystem and a separate embeddable oi-kit runtime.
- Useful inspection and approval pipeline.

Limitations:
- Electron desktop shell.
- Auto mode defaults to approving tool calls; HLNA must disable/remove it and default to explicit approval.
- Telemetry/OpenTelemetry features must be excluded from an HLNA build.
- Built-in Computer Controller is not a Windows desktop-control solution.
- oi-kit is alpha and embedding it requires HLNA to provide host storage, effects, policy, tools and UI.

Provisional role: continue as runtime candidate, but compare against Sentient and Conduit rather than assuming it wins.

### 5. Monaw — useful Windows-first permission and sandbox source
Repository: https://github.com/kailiang0120/monaw  
License: Apache-2.0  
Architecture: Electron + React frontend, local Python/FastAPI backend, browser extension.

Strengths:
- Workspace-scoped project/file work, browser automation, Windows app control, MCP integrations, Git diff review and undo.
- Documented layered permission model: profiles, path/app access grants, approval tickets, sandboxing and tool-specific policy.
- Unknown mutating MCP tools require approval under Default/Auto Review.
- Docker enforce mode fails closed when isolation is unavailable; it does not silently fall back to host execution.
- Tests use pytest, Vitest, Node's test runner and TypeScript.

Limitations:
- Windows-focused; not a cross-platform HLNA foundation.
- Electron + Python stack.
- Some sandbox modes are explicitly advisory host execution, not isolation; only strong Docker mode provides the documented container isolation.
- Local provider support and exact Ollama compatibility need confirmation from source/config, not README assumptions.
- Modest project size/community compared with mature whole-app candidates.

Provisional role: Windows permission, workspace, approval-ticket, diff and sandbox reference; possible source for isolated Windows components.

### 6. NOVA — promising packaging reference, not a leading foundation yet
Repository: https://github.com/GoatSecurity/nova-ai  
License: MIT.

Strengths:
- Windows-first standalone installer (README reports 353.72 MB), bundled Python runtime, user-mode install, DPAPI credential encryption, graphical uninstaller and data-retention choice.
- Ollama/LM Studio, MCP, skills, web research, terminal/file operations and computer-use claims.
- No separate Python/Git/Node installation required for the packaged Windows build.

Limitations:
- Repository appears very small (3 stars at inspection); maintenance depth, release cadence, CI and security review need verification.
- Python architecture and installer are not lightweight.
- A security page is not proof of a hardened execution boundary; audit actual dispatch and sandbox code before reuse.

Provisional role: packaging/onboarding/DPAPI reference only pending maturity and source audit.

### 7. Pan-Agent — selective Tauri and Windows automation components
Repository: https://github.com/Euraika-Labs/pan-agent  
License: MIT. GitHub README says GitLab is canonical and GitHub is a mirror; parity remains unverified.

Earlier source audit found:
- Stock desktop chat does not send tool schemas; the tool catalog is not a working chat execution integration and the toggle route is unimplemented.
- Backend API clients that submit schemas can reach a dispatcher with a five-name approval allowlist; other registered names bypass that approval path.
- Bot execution path bypasses the interactive approval handler.
- Recovery coverage is incomplete and not every mutation has an obvious journal receipt.
- Linux PC control is X11/XWayland, not native Wayland.

Provisional role: selected Windows Go automation handlers and Tauri/React patterns only, behind a single separately audited policy boundary.

### 8. Interpreter Workstation — security and runtime reference
Repository: https://github.com/openinterpreter/interpreter-workstation  
License: Apache-2.0 project source; submodules/assets may have separate terms.

Earlier audit found its Windows installer at approximately 793 MiB, with a substantial OIX runtime and auxiliary runtimes. It remains valuable for structured approval concepts, durable goals and host/runtime boundaries, but is a poor lightweight whole-app base unless a measured modular build changes the result.

## Revised candidate ranking for the next proof

This is a research priority, not a final selection:

1. Sentient — best new personal-assistant feature/architecture candidate; prove alpha stability, policy implementation, build/release, AGPL implications and low-resource performance.
2. Conduit — best new Tauri/Rust candidate; prove workflow/agent maturity, Windows sandbox guarantees, packaging and AGPL implications.
3. Personal Jarvis / Dodaios — broadest product-level feature candidate; prove source maturity, build complexity, resource footprint and policy details.
4. Goose Desktop — strongest existing agent ecosystem candidate; prove that Auto can be removed, telemetry excluded, and Windows computer-use supplied.
5. Goose oi-kit — Rust embedding route; compare actual integration effort against reusing Conduit's full Tauri app.
6. Monaw — selective Windows permissions/sandbox source, not a cross-platform base.
7. Pan-Agent — selective Windows automation source only unless the major tool and policy gaps are fixed upstream.
8. NOVA — packaging reference until maturity/security are verified.
9. Interpreter Workstation — policy/runtime reference due to package size.

## Next source-audit work

For the top five, inspect the real source rather than relying on feature descriptions:
- Exact agent loop and all dispatch paths, including background/scheduled/messaging tasks.
- Default-deny behavior for unknown tools and newly registered capabilities.
- Whether approval is tied to exact arguments, target, session and action; whether arguments can change after approval.
- Whether every mutation produces an action receipt and whether undo claims match actual reversers.
- Shell/code isolation: filesystem, network, process, credential and resource boundaries; fail-closed behavior.
- Browser/computer-use permission boundary and untrusted-content handling.
- Secret storage, local API authentication, renderer isolation, CSP and telemetry.
- Ollama tool calling, small-model behavior, memory/persistence and cancellation.
- Actual fresh Windows installer size and dependency requirements; Linux/CachyOS packaging and Wayland capability.
- License of every copied component, bundled asset and submodule.

## Decision policy

- All earlier shell, language, framework and foundation preferences are revisable.
- Do not preserve Tauri or Electron for ideological reasons; choose the product path with the best reliability, UX, resource profile and delivery effort.
- Prefer one complete product where it is genuinely safer and cheaper to adapt; otherwise reuse isolated components behind clear interfaces.
- Do not create a multi-agent Frankenstack with overlapping agent loops, memory stores, permission systems or browser engines.
- No foundation is selected by this audit. No code has been copied or merged. HLNA_v3 remains untouched until the evidence-backed foundation decision.
