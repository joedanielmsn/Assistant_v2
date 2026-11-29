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


## Source-level follow-up — Sentient, Conduit and Dodaios (29 November 2026)

### Sentient: approval design is substantially stronger than the initial README-level assessment

Inspected source paths:
- sentient/agent/loop.py
- sentient/agent/approvals.py
- sentient/agent/grants.py
- sentient/tools/base.py
- sentient/tools/registry.py
- sentient/terminal/guard.py
- sentient/terminal/service.py
- sentient/sandbox/service.py
- sentient/sandbox/backends.py
- sentient/sandbox/policy.py
- sentient/agent/subagents.py

Positive findings:
- Chat, tasks, subagents, proactive work and voice use the reusable Agent.run_loop; unknown tool names and names outside the supplied tool subset are refused in _plan_call.
- Risk is evaluated in code per tool call. A risk_fn error is treated as Risk.exec, not downgraded. Approval prompts carry exact tool arguments, risk, target, untrusted-content context and only the offered decisions.
- Grants are scoped to a tool and task or time window, and cannot cover purchases, untrusted-content-triggered outbound calls, host terminal commands, or code execution. Approval choices are checked against what the broker originally offered.
- Lasting Never/Ask/Allow/Only-if-I-asked/Hand-it-to-me rules are evaluated in code. Unprompted tasks are restricted to lookups and Sentient-internal changes. Untrusted content triggers additional approval for data leaving the system, regardless of an Allow rule or approval mode.
- Subagents use the same loop but with use_approvals=False and a code policy that refuses Risk.send or higher, and refuses any tool that would need approval. This is a deliberate hand-back to the parent assistant, not an approval bypass.
- Terminal is disabled by default and requires the user to add allowed folders. Host commands have Risk.exec, ask each time (no chat grant), run with a secret-stripped environment and timeout/process-tree cleanup. There is a hard-coded destructive-command blocklist, explicitly described upstream as a seatbelt rather than the security boundary.
- Code execution defaults to backend=auto: Docker when available, otherwise a separate local process. Docker can be configured without network and has CPU/memory/process limits. The local process backend uses a temporary folder, reduced environment, timeout and process-tree cleanup, but is not an OS sandbox. Therefore the default fallback is not isolation.
- Approval mode defaults to ask; it asks for changes outside Sentient, outbound sends, deletes and code. Internal writes may proceed without interruption in ask mode.

Important open risks:
- Tool and integration decorators default to Risk.read. Existing source conventions and examples explicitly annotate risk, but this default means an omitted risk annotation can silently classify a mutating tool as read-only. Before adoption, audit every built-in and third-party tool declaration and add a registry/test invariant that rejects missing or unsafe risk metadata. Do not assume the README's approval claims prove complete metadata coverage.
- The process fallback for code execution is not a sandbox. HLNA should either require a real OS/container sandbox for untrusted code or disable code execution when strong isolation is unavailable; it must not silently downgrade.
- The approval engine is sophisticated, but the full integration surface still needs audit for plugins, browser, MCP, messaging channels, APIs, task resume paths and any direct tool invocation outside Agent.run_loop.
- The default terminal folder model limits the starting directory, not the process's complete filesystem read/write access. It is not a filesystem sandbox.
- The Windows process Job Object is for process-tree cleanup, not filesystem/network isolation.

Revised assessment: Sentient has the strongest approval/risk architecture inspected so far, but its code-execution fallback and risk-metadata defaults are material issues. It is a serious candidate, not yet security-cleared.

### Conduit: source confirms a real Windows confinement mechanism and conservative MCP consent

Inspected source paths:
- apps/desktop/src-tauri/src/workflows/permissions.rs
- apps/desktop/src-tauri/src/workflows/confine.rs
- apps/desktop/src-tauri/src/workflows/computer.rs
- apps/desktop/src-tauri/src/connector_runtime/execution.rs
- apps/desktop/src-tauri/src/connector_runtime/consent.rs
- apps/desktop/src-tauri/src/agent_tools.rs

Positive findings:
- MCP execution resolves a cached capability by connector version and tool name; absent or filtered capabilities are refused.
- MCP consent uses the live tool declaration. Only a tool explicitly declared read-only (Conduit permission level or standard readOnlyHint) runs automatically; undeclared tools prompt.
- Tool calls are persisted as Pending before consent, then have a terminal status recorded. Results are size-capped, redacted before persistence/display, and kept out of prompt reinjection by the current connector-runtime contract.
- Scheduled workflows require the user to approve a set of required permissions before enabling the schedule. If the workflow later exceeds that set (new host, provider, tools or edited steps), it pauses for a review instead of silently expanding permissions.
- Windows workflow commands use a restricted token with write access limited by ACLs to the workflow folder and per-run temp folder, plus a Job Object that kills descendants and severely throttles network bandwidth. The code comments explicitly document limitations: it is not full network blocking, and user-writable folders remain writable.
- The Windows confinement can be disabled for compatibility via allow_outside. This opt-out must remain explicit and clearly disclosed; verify that the user is asked before each out-of-folder execution and that it cannot be enabled by model-controlled workflow input.
- File writes/edits default to Ask in ComputerConfig; Free mode is a deliberate workflow setting.

Release evidence:
- v1.0.0-rc.40 (26 Nov 2026) has a Windows x64 setup executable of about 20.2 MiB, Linux DEB about 32.7 MiB, and Linux AppImage about 109.2 MiB.
- Detached signature assets exist, but README says OS installers are not code-signed; do not equate a .sig file with Authenticode signing.
- The product is still a release candidate and AGPL-3.0-only. Its CLA/commercial-license path requires review.

Revised assessment: Conduit is now the strongest measured lightweight Tauri/Rust candidate and has a more meaningful Windows folder-confinement design than a simple allowed-working-directory check. It still lacks full desktop mouse/keyboard control in the reviewed computer workflow and is not yet a complete Helena-style personal assistant.

### Personal Jarvis / Dodaios: strong product maturity, but much heavier and not a clean local-first fit by default

Inspected source/docs:
- dodaios/safety/action_policy.py
- dodaios/safety/approval.py
- dodaios/safety/approval_surface.py
- docs/agent-sandbox.md
- docs/risky-actions.md
- docs/privacy-safety-and-support/privacy-and-local-data.md
- docs/desktop-installers.md
- docs/code-signing-policy.md
- docs/licensing.md
- pyproject.toml

Positive findings:
- Central action policy classifies free/ask/confirm/block actions and is shared by browser, tool gate and chat approval bridge. Confirm actions cannot be bypassed; unattended approval surfaces fail fast instead of waiting for a person who cannot answer.
- A dedicated Docker code-sandbox mode requires Linux containers, refuses fallback when Docker/image is unavailable, and runs disposable unprivileged containers with networking disabled, read-only root filesystem, no host mounts, no credentials and no Docker socket. It has CPU/memory/process/temp-storage/time limits and explicit validation tests.
- Broad product maturity: persistent agents, missions, memory vault, routines, computer use, voice, MCP and cross-platform installer workflows.
- v5.7.0 (23 Nov 2026) is MIT-licensed according to its tagged LICENSE and docs/licensing.md; older 2.0.0–5.6.0 releases were Apache-2.0. The exact tag matters when reusing source.
- Release includes checksums and signed installer-update metadata. The Windows installer is approximately 399.0 MiB; Linux AppImage approximately 287.5 MiB and DEB approximately 414.8 MiB.
- The current code-signing policy says the Windows installer is unsigned until the SignPath Foundation application is approved and a signed release ships.

Important limitations:
- Product is a meta-orchestrator for coding agents, not a general-purpose Helena-style personal assistant. Its architecture has several distinct agent/workflow systems that HLNA would need to simplify or selectively reuse.
- Computer Use is documented for Windows, macOS and Linux X11; Wayland and headless sessions refuse screen control. Its docs state there is no desktop on/off control and fresh installs enable Computer Use, which conflicts with HLNA's optional/off-by-default screen awareness.
- A local Docker sandbox exists, but it is a separate mode; ordinary host command execution and full desktop control are not equivalent to that sandbox.
- Privacy documentation says local Flight Recorder is on by default and stores screenshots locally; screenshots are sent to the selected vision model for Computer Use. This must be disabled or redesigned for HLNA's privacy defaults.
- Local model support exists, but the broad runtime and optional voice/media dependencies may be heavy. The 399 MiB Windows installer is direct evidence that this is not the lightweight route.
- The current project has a complicated license history; use the exact v5.7.0 MIT tag and inventory all third-party components. Do not assume older 2.0–5.6.0 source has MIT terms.

Revised assessment: Dodaios is the most mature broad product candidate in this expanded set, and its policy, sandbox, mission and installer systems are valuable references. Its 399 MiB Windows installer, default-on screen capture, Wayland limitation and coding-orchestrator focus make it less attractive as an unmodified HLNA foundation.

## Revised measured release comparison

| Candidate | Windows installer | Linux package | Current maturity / licensing caveat |
|---|---:|---:|---|
| Conduit v1.0.0-rc.40 | 20.2 MiB | 32.7 MiB DEB / 109.2 MiB AppImage | Release candidate; AGPL-3.0-only; unsigned installers |
| Dodaios v5.7.0 | 399.0 MiB | 414.8 MiB DEB / 287.5 MiB AppImage | Beta; MIT from v5.7.0; unsigned Windows installer per signing policy |
| Sentient | No published signed installer observed | No release asset observed | Alpha; AGPL-3.0; build/package proof still required |
| Goose Desktop v1.61.1 | ~155.9 MiB | Earlier audit measured Linux assets | Apache-2.0; Auto mode and telemetry require changes |

Sizes are release-asset measurements, not estimates of installed disk usage or runtime memory. A smaller installer is not by itself proof of a better product.


## 3. LaRuche — new serious Rust/Tauri candidate and source audit (29 November 2026)

Repository: https://github.com/infinition/LaRuche  
License: MPL-2.0.  
Status: beta; README reports 741 Rust workspace tests and CI. The inspected latest release is v1.7.0 from 14 September 2026, despite substantial newer main-branch activity. Treat the main-branch source and released installer as different versions until parity is checked.

### Why it matters

LaRuche is unusually close to HLNA's desired product:
- Rust agent engine, Tauri desktop shell, bundled web UI and a local server/node.
- Ollama, llama.cpp, LM Studio, vLLM, OpenAI-compatible endpoints, Anthropic and Codex auth.
- SQLite/FTS5 memory graph, optional embeddings, sessions, skills, schedules, watchers, missions, specialists and multi-agent deliberation.
- 89 built-in tools in the README's current main-branch description, including files, shell, git, browser, web, scheduling and computer control.
- Native Rust Windows desktop control: screen capture, accessibility tree, mouse, keyboard, clipboard and window management; visible halo and emergency stop.
- Chrome extension controls the user's existing browser profile, including signed-in sessions; consent banners are reported rather than accepted automatically.
- Loopback bind by default, authentication for mutating routes, restricted CORS, sanitized chat rendering and secret substitution at execution time.
- Windows installer v1.7.0: about 13.2 MiB NSIS / 19.5 MiB MSI. Linux DEB about 22.6 MiB / AppImage 93.8 MiB. Portable Windows archive about 28 MiB. These are excellent packaging sizes.

### Source-level positive findings

Inspected:
- laruche/laruche-permissions/src/lib.rs
- laruche/laruche-essaim/src/permissions.rs
- laruche/laruche-essaim/src/approbation.rs
- laruche/laruche-essaim/src/butinage_pont.rs
- laruche/laruche-essaim/src/abeilles/ordinateur.rs
- laruche/laruche-essaim/src/abeilles/shell.rs
- laruche/laruche-essaim/src/abeilles/execute_code.rs
- laruche/laruche-node/src/mcp.rs
- laruche/laruche-node/src/mcp_pare_feu.rs
- laruche/laruche-essaim/src/config.rs

Positive findings:
- A single central AbeilleRegistry execution function is documented as the mandatory enforcement point; disabled tools are checked there, not merely hidden from the model. MCP calls route through that registry execution path.
- The tool permission engine has explicit Allow/Ask/Deny decisions, user deny rules take precedence over allows, and Default mode asks when there is no matching allow/path rule. Plan mode denies writes.
- Tool calls can be wrapped by tool_call for dynamic tool selection; the approval layer unwraps the inner tool and judges the effective action rather than approving the harmless wrapper. run_script is treated as a multi-step sensitive action.
- Smart approvals use a pure decision core; the auxiliary judge is given a bounded action summary, strips comments, and fails closed to Escalate on timeout, errors or unparsable responses.
- Computer control is marked NeedsApproval. Its action-specific pattern key distinguishes capture from clicks and other operations, so approval of one class does not automatically approve every computer action.
- The computer-control tool refuses to interact with LaRuche's own window (preventing it from clicking its own approval UI) and yields when the user physically moves the mouse.
- The central tool registry applies disabled-tool settings to chat and MCP; an external client cannot call a disabled tool simply by remembering its name.
- Shell and Python execution have timeouts, output limits and process cleanup. The shell can optionally run in a Docker container with no network and CPU/memory/process limits.

### Material security and adoption caveats

1. **Autonomous approval is permissive by default.** Config has smart_approvals enabled by default, while approbation_stricte is false by default. In a context with no human approval channel, an unresolved/ESCALATE call is allowed unless strict mode is enabled. This is explicitly tested and described as historical autonomous behavior for cron/scout/watchers. HLNA must set strict mode by default and independently test every unattended entry point.
2. **The auxiliary model can approve sensitive calls without a human.** With smart_approvals on, the judge runs before the human prompt and an APPROVE verdict authorizes the call. This is not equivalent to deterministic exact-action human approval. HLNA should not use an LLM judge as the authority for consequential actions; it may only advise/escalate.
3. **Approval memory is by pattern class, not exact arguments.** This reduces friction, but it is broader than HLNA's intended exact-action approval. Rework to bind approvals to the exact action, arguments, target, session and relevant state.
4. **Code and shell are not sandboxed by default.** Shell uses the host shell unless ESSAIM_SANDBOX_DOCKER=1 and Docker is available. execute_code runs the host Python interpreter directly with a timeout; it is not an OS/container sandbox. HLNA must disable these paths until a real sandbox is available, or require strong isolation and fail closed.
5. **MCP token authentication is opt-in.** Config says mcp_token_actif defaults false; the source comment explicitly warns that any local process can then call the MCP tools, including shell. HLNA should enable auth by default, scope capabilities, and not expose privileged tools on an unauthenticated local endpoint.
6. **Auto permission mode exists.** It allows tools broadly and must not be offered as a default or unattended HLNA mode. User deny rules remain first, but this is not sufficient as the main authorization boundary.
7. **Linux/Wayland desktop control is not established.** The README explicitly describes the Windows accessibility tree; the source uses cross-platform capture/input libraries, but no native Wayland support was found in the inspected docs. Verify X11/XWayland/native Wayland separately on CachyOS.
8. **Release freshness is a concern.** Latest published v1.7.0 is dated 14 September 2026, while the main branch has continued changing. Inspect the exact tagged source, release pipeline, signatures, SBOM and provenance before adopting any release asset.
9. **Community and maintenance concentration.** About 35 GitHub stars and one visible maintainer/fork at inspection, despite 1,091 commits and a large Rust workspace. The test count is promising, but independent review and bus-factor risk remain.
10. **Fresh-install model dependency.** The desktop installer is small and includes the node, but local inference still expects an external provider/runtime such as Ollama or llama.cpp. A truly no-prerequisite HLNA installer needs a guided first-run model/runtime setup, or an explicitly selected cloud provider.

Revised assessment: LaRuche is now a leading whole-app / Rust-Tauri foundation candidate because it combines a very small installer, native Windows control, local models, memory and a single Rust execution engine. It is not security-cleared. The permissive autonomous defaults, model-judged approvals, broad pattern grants, unisolated host execution and optional MCP auth must be corrected before HLNA can safely adopt it.

## New candidates discovered in the second expanded sweep

### xopc — broad local-first assistant and workspace
https://github.com/xopcai/xopc (MIT)
- Personal Agent for everyday life, project workspaces, memory, delegated tasks, artifacts, tools, MCP, voice and mobile/desktop/web access.
- Electron/Vite stack; desktop app for Windows/macOS/Linux; computer-use preview only on Windows x64 and macOS, with compatible GUI/visual models.
- Local model service supported, but XOPC Cloud is also a primary onboarding path. Local-only defaults, no telemetry and exact action policy need source audit.
- Provisional role: product UX and task/memory/workspace reference, not a foundation yet.

### Thoth — feature-rich but very early
https://github.com/zeroitp/Thoth (Apache-2.0)
- Forked from row-bot; repository had 0 stars and 203 commits at inspection.
- Nice ideas: local Ollama, 30 core tool modules, knowledge graph, workflows, voice, MCP, sandboxed plugins, shell/browser, one-click Windows/macOS installer.
- Destructive actions are approval-gated; background task permissions can be configured per task. Strong isolation and real release/build maturity remain unverified.
- Provisional role: feature and UX reference only until maturity and policy code are audited.

### SenClaw — Rust agent daemon with Flutter desktop
https://github.com/SenClaw/senclaw (MIT)
- Single Rust daemon, SQLite, permissions, memory, DAG teams, scheduling, MCP apps, channel adapters, desktop app. Current desktop shell is Flutter and has Windows/Linux/macOS bundles.
- Only 1 GitHub star and no repository releases at inspection; local inference via MLX is described specifically for Apple Silicon. No evidence of Ollama support for Windows/AMD/NVIDIA targets.
- Provisional role: architecture ideas only, not a foundation.

### Nekko Agent — local model and coding workspace
https://github.com/nekko-labs/nekko-agent (MIT)
- Strong local-model story: built-in local model server, Ollama/LM Studio/vLLM, context inspector, privacy shield, approvals, recovery, scheduled tasks, subagents and MCP.
- Rust/TypeScript desktop; Node 22 + Rust required to build. Windows release builds currently unsigned.
- Product focus is coding/cowork rather than a broad personal assistant; computer-use breadth and general assistant features need further proof.
- Provisional role: model-server, context inspection, file recovery and coding-workspace reference.

### zanto — small Tauri/Rust consented workspace
https://github.com/satyamyadav/zanto-rust (MIT)
- Tauri/Rust, Ollama and 10+ providers, keychain, no telemetry, SQLite resumable sessions, consented file/shell/web tools, rich artifacts.
- v1.0.0 early release; 3 stars at inspection; Windows builds unsigned. No broad native computer control, proactive assistant or voice system documented.
- Provisional role: focused Rust provider/consent/artifact reference, not a whole-app foundation.

### Thoth, SenClaw, xopc, Nekko and zanto are recorded as exploratory references, not promoted to the top shortlist until their source, platform and test evidence justify it.

## Revised top candidates for proof-of-fit

1. **LaRuche** — best newly discovered Tauri/Rust whole-app fit and smallest measured full Windows installer; needs strict-policy, sandbox, MCP-auth and release-freshness remediation.
2. **Sentient** — strongest personal-assistant architecture and approval model; alpha/Electron/Python, process fallback and risk-metadata audit remain blockers.
3. **Conduit** — best measured Tauri/Rust workflow foundation with strong Windows folder confinement; release candidate and AGPL-3.0-only, lacks full desktop control.
4. **Personal Jarvis / Dodaios** — broad mature product with strong Docker sandbox, but 399 MiB installer, default-on Flight Recorder and X11-only Linux computer control.
5. **Goose Desktop / oi-kit** — mature runtime and ecosystem; Electron, Auto default, telemetry build changes and Windows desktop-control gap.
6. **Personal Jarvis/Dodaios, Monaw, Pan-Agent, NOVA and Interpreter Workstation** — retain their previously described selective roles.
7. **xopc, Thoth, SenClaw, Nekko Agent and zanto** — exploratory references pending source-level proof.

This ranking is only a research priority. No foundation is selected.


### Critical clarification — LaRuche's approval gate is not enforced by the registry itself

A deeper dispatch-path trace found an important distinction that must not be missed:

- The actual chat-agent approval decision is performed in the Butinage bridge before it dispatches a tool.
- AbeilleRegistry::executer validates arguments, masks secret echoes and enforces disabled_tools, but it does **not** itself call the permission engine or approval broker.
- The HTTP/stdio MCP server calls AbeilleRegistry::executer directly. Therefore MCP tool calls do not traverse the chat-agent approval gate. The optional MCP token is disabled by default; the source explicitly notes that any local process can call tools (including shell) when token auth is off.
- The CLI also calls AbeilleRegistry::executer directly. That is a user-invoked interface, but it demonstrates that the registry is not a universal policy boundary.
- run_script also dispatches its inner steps through the registry. The outer run_script call is marked sensitive and goes through the agent approval path, but inner tool actions are not individually re-authorized.

This corrects the earlier shorthand that the registry is the mandatory execution-enforcement point: it is the mandatory disabled-tool/argument-validation point, not a universal approval point.

**Adoption blocker:** HLNA must move authorization into a capability broker that every entry point uses (chat, MCP, CLI, schedules, scripts, helpers and external channels). The broker must bind approvals to the exact action/arguments/target/session, and no alternate dispatcher may invoke tools directly. Any endpoint without an interactive approval surface must fail closed for actions requiring approval. Enable authentication for local tool endpoints by default.


### Release-tag parity check — LaRuche v1.7.0

The critical approval findings are not limited to unreleased main-branch changes. I fetched the exact v1.7.0 tag for the MCP handler, permission policy, configuration, registry and approval files. The tagged release also has the direct MCP-to-registry execution path and the same opt-in MCP token, smart-approval and strict-unattended configuration. Therefore the published 13.2 MiB Windows installer should be treated as carrying the same architectural risks unless a binary-level check proves otherwise.

This makes the security remediation a required fork change, not merely a reason to wait for an upstream fix. The current main branch is also not a drop-in safe alternative: the same dispatch architecture is present in the inspected source.


### LaRuche Wayland build check — native input is not enabled in the inspected build

I checked the exact dependency configuration rather than relying only on the upstream crate feature tables:
- LaRuche's lockfile pins enigo 0.6.1 and xcap 0.9.8.
- LaRuche's laruche-essaim Cargo.toml declares enigo without enabling its optional Wayland/libei features.
- The lockfile contains x11rb/xkbcommon for enigo, but no wayland-client or reis/libei backend dependencies.
- XCap's v0.9.8 implementation-status table marks Wayland screen/window capture as not fully supported.

Therefore the inspected LaRuche build's Linux input backend is X11, not native Wayland. On CachyOS KDE Wayland, XWayland apps may be controllable through the X11 path, but native Wayland application control and reliable screen capture are not established. A real portal/libei-based backend would need to be added and tested; this is a required Linux milestone, not a minor compatibility note.


### LaRuche privacy/telemetry check

A source search for telemetry, analytics, PostHog and Sentry found no matches in the inspected repository. The Chrome extension's privacy document explicitly says it has no advertising, analytics, tracking SDK or developer-run data collection service; it connects to the local node. The docs site also states no CDN, webfont or analytics. This is a positive signal, but it is not yet a full binary/dependency audit. HLNA still needs a build-time telemetry inventory and outbound-network test before claiming zero telemetry.


## Third-wave research — JARVIS, Operance and Touri (29 November 2026)

### JARVIS (Spidey007-Arch) — strong Windows personal-assistant reference; not yet a foundation

Repository: https://github.com/Spidey007-Arch/jarvis  
License: MIT. Latest tag v1.4 (24 Oct 2026); latest inspected commit 15 Nov 2026. Windows 10/11 only. No installer or prebuilt release assets; setup requires Git, Python 3.12, Node LTS, Rust, Visual Studio Build Tools and a manual dependency script.

Product coverage is unusually broad:
- Tauri 2 + React/TypeScript UI, Rust shell/supervisor, Python 3.12 FastAPI backend and Windows agent.
- Voice (Gemini Live plus local wake-word/STT/TTS path), screen/computer control, browser, file/document work, local model via Ollama, multi-provider support, reminders, timers, calendar, workflows, proactive agents, connectors and MCP/A2A.
- 99 registered tool specs in the inspected backend.
- Settings, keys and tokens stored under the user's local application data; provider keys encrypted with Windows DPAPI. Backend API routes require a random startup token; A2A uses a separate key.
- Central capability policy maps actions to Allow/Ask/Block; sensitive classes are locked to Ask. Both chat tool calls and Live Voice tool calls invoke the permission decision function. Requests from another AI are forced to Ask even if the owner's standing policy allows the action. Background automations use the same chat path and therefore wait for approval rather than silently bypassing the gate.
- Code sandbox is a separate Python process with audit hooks blocking network, subprocess, native Windows API access, writes outside its temp folder and registry access; Windows Job Object limits memory/processes/time. The project explicitly says this is an accident/casual-harm guard, not a VM against active breakout attempts.
- Test report dated 14 Nov 2026 manually exercised 50 real requests: 39 passed, 6 worked with problems, 5 failed (two failures were unconfigured Gmail/WhatsApp). Notable product reliability issues: duplicate Calculator typing produced a wrong answer; system status was measured seven times; reminder cancellation looped; some operations took up to two minutes; Gmail read timed out. This is useful real-machine evidence, not a clean release certification.

Source-level permission gaps found:
1. permissions.capability() does not classify type_text, press_keys, or clipboard_set. These ToolSpecs use the default auto risk, so they can bypass capability confirmation. type_text pastes into the focused window and press_keys can press Enter or other controls; these are consequential computer-control primitives.
2. web_click is not classified by the capability map and its ToolSpec uses default auto risk. web_type is in the outbound set but only becomes send_data_out after private data has already been read. Browser clicks can therefore perform actions that the high-level safety docs say should always ask.
3. The run_command classifier uses PowerShell command-string regexes. It is a useful layer, not a robust semantic boundary against aliases, indirection, scripts or other equivalent command forms.
4. The permission layer is capability-based, not exact-action argument approval for all classes. Full Control intentionally allows many everyday capabilities. HLNA would need narrower exact-action grants and universal default-deny metadata.
5. The source supports Windows only; Linux and native Wayland are absent.

Assessment: best new reference for Windows-first personal-assistant UX, integrated voice, memory, real user workflows and capability-policy UI. It is not a ready foundation: no installer, Windows-only, manual prerequisites, some slow/incorrect real-task outcomes, and the keyboard/browser action gaps must be corrected before any reuse.

### Operance — specialist Linux/KDE Wayland desktop-action layer

Repository: https://github.com/raunakkathuria/operance  
License: MIT. Current public beta v0.1.0-beta.9 (7 Jun 2026); latest inspected commit 31 Jul 2026. Fedora KDE Plasma on Wayland is the only current verified release target. Windows and macOS provider files are scaffolds, not working adapters. Python 3.12+; packaged Fedora RPM measured about 273.8 MiB.

Positive source findings:
- A portable typed-action core: deterministic intent, bounded planner, schema validation, explicit risk tiers, execution policy, executor, audit store and undo support.
- Unknown tools and invalid arguments are rejected by a closed typed registry and validator. A plan is normalized against registry safety metadata before policy evaluation.
- Tier 2 or explicitly confirmation-required actions pause; Tier 3+ actions are denied. Confirmation preview exposes the affected resource and rollback hint.
- MCP tool calls also pass through validation and the same execution policy; it does not simply dispatch the raw tool. This is a useful common-boundary design.
- Linux adapter has a KDE/Wayland-specific provider and typed host operations rather than arbitrary shell commands. It reports a current-release verified subset instead of claiming every declared tool works.
- Deterministic actions work without a model; an optional local OpenAI-compatible planner can be enabled only after readiness checks. This is a good pattern for small, reliable OS actions.
- Current public supported subset includes app launch/focus/quit, file search and selected desktop file changes, window listing/switching, notifications, time, battery, Wi-Fi and audio. It is not a full general-purpose PC automation layer.

Important caveats:
- MCP exposes an operance.confirm_pending control tool. The current MCP server implementation executes the pending plan when this tool is called, without independently proving that a human approved it in the desktop UI. A connected agent may therefore confirm its own pending action. This needs a human-origin confirmation token or separation of the MCP control surface from the user's confirmation surface.
- The public product is intentionally small and deterministic, not a memory-rich personal assistant. It has no Windows implementation yet.
- Only Fedora KDE Wayland is release-verified. CachyOS/Arch KDE Wayland compatibility is plausible but untested; individual actions depend on host utilities and compositor protocols.
- The packaged RPM is large for a lightweight OS-control helper; voice/STT/UI dependencies contribute. The public beta support contract is narrower than the source's overall typed registry.
- No foundation-grade release history or broad multi-platform evidence yet.

Assessment: not an HLNA whole-app foundation. It is a promising OS-adapter and typed-action-policy reference for native Wayland, especially if HLNA wants deterministic system actions without exposing arbitrary shell. It requires an MCP confirmation redesign and actual CachyOS validation before code reuse.

### Touri — isolated coding-agent/workspace reference

Repository: https://github.com/touri-ai/touri  
License: Apache-2.0. Latest inspected commit 3 Nov 2026; no published GitHub release assets observed. Tauri v2 + Rust shell, Bun sidecar and React UI.

Useful components and patterns:
- Persistent bots with separate instructions, memory, skills, branching history and scheduled routines.
- Existing Codex, Claude Code and OpenCode runtimes rather than a custom coding model stack.
- workspace-write with approvals as the default; full access requires explicit choice.
- Optional bot machines using rootless Podman or Docker on Linux; on macOS Apple container. This can keep coding-agent work isolated from the main assistant and user's personal files.
- Per-thread MCP tokens and approval prompts; agent browser supports human takeover; computer use is opt-in with visible indicator and kill switch.
- File drop grants are short-lived, single-use, reject symlinks and oversized files, pin file identity and are redeemed over an authenticated host bridge.
- The implementation spec and decisions document carefully distinguish the host, bot, browser and machine trust boundaries.

Limitations:
- It is primarily a persistent coding-teammate manager, not a general personal assistant. It depends on installed coding-agent CLIs or API providers and does not provide a self-contained Ollama-first general assistant runtime.
- No prebuilt release observed; Linux/Windows packaging and support need validation against actual builds. Some docs describe macOS-first historical scope while the current README describes cross-platform support, so platform parity must be proven.
- Its server deployment docs explicitly say bots are ordinary processes sharing a user, not isolation boundaries between mutually untrusted people. Containers are a bot-machine option, not a universal isolation guarantee.

Assessment: do not select as HLNA's core. Reuse ideas for a separately permissioned coding workspace, MCP token scoping, file grants and containerized specialist agents.

## Updated candidate roles after third-wave research

- LaRuche: strongest lightweight Rust/Tauri whole-app candidate so far, but serious approval and dispatch remediation required; Linux native Wayland remains a blocker.
- Sentient: strong personal-assistant architecture and risk-based approval; alpha and sandbox fallback / risk-metadata issues remain.
- Conduit: strong Rust/Tauri workflow and Windows confinement; AGPL-3.0-only, release-candidate status and no complete desktop-control surface.
- JARVIS (Spidey007-Arch): strongest Windows personal-assistant UX and manual real-PC test evidence; Windows-only, no installer, manual prerequisites and policy gaps in keyboard/browser actions.
- Operance: best focused Linux/KDE Wayland typed-action layer; not a full assistant, only Fedora release-verified, no Windows adapter, and MCP confirmation surface needs redesign.
- Touri: best coding-agent isolation/workspace and MCP/file-grant reference; not a general assistant or Ollama-first foundation.
- Dodaios, Goose/oi-kit, Pan-Agent: retain previously recorded selective product/runtime references.
- xopc, Thoth, SenClaw, Nekko Agent, zanto, OpenTARS, Orbit: remain exploratory until further source-level proof.

No candidate is selected. The most promising overall route may be a mature personal-assistant base plus a separately verified OS-action layer, rather than expecting one repository to solve Windows, native Wayland, memory, voice, browser, permissions and packaging equally well.


## Fourth-wave candidates — OpenClaw, Leon, Proactive Agent, Ambient and Rust Assistant (29 November 2026)

### OpenClaw — mature gateway and channel ecosystem; not a lightweight desktop foundation

Repository: https://github.com/openclaw/openclaw  
License: MIT. Latest inspected release v2026.11.12, published 29 Nov 2026. Active foundation stewardship, cross-platform gateway, native companion apps/nodes, broad channel integrations, replaceable model providers and agent harnesses.

Strengths:
- Strong gateway/client/node separation: one local control plane owns sessions, tools, events and messaging channels; clients and device nodes connect over authenticated WebSockets.
- Device pairing, typed protocol schemas, capability declarations, challenge signatures and role-aware command surfaces.
- Explicit trust architecture separates trusted gateway from untrusted execution; versioned state/migrations and strong release evidence.
- Broad channel support (20+), voice/device nodes, browser, screen/camera/location, memory, scheduling and plugins.
- Can use local models and alternative agent harnesses; good as a possible integrations/gateway subsystem rather than a desktop UI base.

Conflicts with HLNA:
- Sandboxing is off by default; host tools execute on the host unless configured otherwise. The project explicitly says sandboxing is not a perfect security boundary.
- Daily update checks/telemetry are on by default and include version/platform/Node/architecture/request-surface data plus approximate location; this can be disabled, but HLNA's no-telemetry policy would require an explicit build/config hardening and regression test.
- Linux release packages measured about 402.7 MiB DEB / 475.8 MiB AppImage for v2026.11.12, conflicting with lightweight distribution goals.
- It is gateway-centric agent infrastructure, not a polished Helena-inspired desktop product. Its trust model is designed for trusted operators; it does not claim multi-tenant isolation between adversarial users sharing a gateway.

Assessment: strong reference for a versioned local gateway, channels, pairing, node capabilities and replaceable agent harnesses. Do not adopt as the whole HLNA application; consider selective channel/gateway components only after telemetry and sandbox defaults are made compatible.

### Leon 2.0 — unusually strong product philosophy, but desktop is not released

Repository: https://github.com/leon-ai/leon  
Long-running personal-assistant project (began in 2017). Current develop branch is an unfinished 2.0 developer preview; desktop application is planned for the first 2.0 alpha but is not released. The legacy stable branch is pre-agentic; current docs are acknowledged as outdated while the new core is being rewritten.

Its stated design goal — warm, cozy, human-centered, personal assistant that remembers what matters — is close to HLNA's desired tone. It is worth following for memory, skills, tool architecture and interaction design, but not a foundation until the 2.0 core and desktop release are available and source-audited.

### Proactive Agent — local voice/memory reference; resource-heavy for HLNA target hardware

Repository: https://github.com/vcostin/proactive-agent  
A local-first Tauri assistant with voice, persistent vector memory and scheduled proactive follow-ups. Windows and Linux are described; installers launch a setup wizard that downloads approximately 4–8 GB of model assets. README states minimum 16 GB RAM, recommends 32 GB+, recommends 8 GB+ VRAM, and 15–30 GB disk. The inspected latest commit is 17 Jul 2026; no GitHub release was observed. A clear reuse license was not found in the inspected root files, so do not copy source until licensing is verified.

Assessment: useful local voice/proactivity reference, but likely too resource-heavy for HLNA's 16 GB RAM / 4 GB VRAM target and not yet proven as a low-friction fresh-install product.

### Ambient — interesting Rust/Tauri local inference concept, but inactive/unlicensed evidence

Repository: https://github.com/LukeSutor/ambient  
Tauri/Rust + Next.js; bundled llama.cpp, Qwen3VL-2B model downloader, Vulkan support, SQLCipher, local OCR, browser-use runtime, agentic memory and optional cloud features. It claims RustPython sandboxed execution and encrypted local credentials.

The inspected repository had no root LICENSE file, no published release assets, and latest commit 16 Feb 2026. Its architecture also includes a Cloudflare Worker and Supabase auth. Do not reuse code without a verified license and a current security/build audit. Retain as an architectural idea reference only.

### Rust Assistant (cedricziel) — small Ollama/skills runtime reference

Repository: https://github.com/cedricziel/assistant  
A minimalist Rust personal assistant using Ollama, portable Agent Skills, a Persona/workspace model, worker sub-processes and MCP. One binary exposes orchestrator, workers, web UI, MCP and chat interfaces. Potentially useful for a small Rust skills/orchestration component, but not a complete desktop personal assistant; platform control, voice, memory depth, permission enforcement and packaging need separate verification.

## Candidate role update after fourth wave

- **Whole-app candidates:** LaRuche, Sentient, Conduit, JARVIS (Windows-only), Dodaios.
- **Specialist platform/action layer:** Operance (Linux KDE Wayland only).
- **Coding-agent workspace/isolation:** Touri.
- **Gateway/channels/node architecture:** OpenClaw.
- **Product tone/memory/skills reference:** Leon 2.0.
- **Local voice/proactivity reference:** Proactive Agent.
- **Potential Rust skills/orchestration component:** cedricziel/assistant.
- **Exploratory only:** Ambient, xopc, Thoth, SenClaw, Nekko Agent, zanto, OpenTARS, Orbit.

No foundation is selected. The emerging architecture hypothesis is a local HLNA-owned desktop shell and universal capability broker, backed by a selected personal-assistant runtime, with separately replaceable OS adapters, channel gateway and isolated specialist workspaces. This is a hypothesis to compare against whole-app reuse, not a decision.


## Fifth-wave deep execution audit — Sentient, LaRuche and Conduit (29 November 2026)

### Sentient v3 — strongest approval architecture; default code execution is the critical caveat

Inspected source at commit e6d599ccd25b762e61880bcea0a1e052dee8d0b8. AGPL-3.0. README explicitly labels v3 alpha. Windows per-user installer builds from source but prebuilt signed downloads are forthcoming; macOS/Linux installers are not yet available. Windows build is unsigned and triggers an unrecognized-app warning.

Strong permission architecture: one reusable agent loop powers chat, tasks, subagents, proactivity and voice; an in-code broker evaluates effective risk per tool/arguments; lasting rules include Never, Always ask, Allow, Only if I asked and Hand it to me; app-level Read only is enforced. Work initiated without the user's request is limited to reads and Sentient-internal changes. After reading outside/untrusted content, outbound calls ask again even if normal allow rules or approvals-off would otherwise apply. A second-look check reviews outbound actions and code. Scoped task/time grants are validated against the choices offered by the pending request. Script bridge blocks tools that need approval and permits reads/internal writes only.

Critical sandbox distinction: default backend is auto — Docker if running, otherwise a separate local process. On a fresh install without Docker, code runs as the user's normal OS account. It has a scrubbed environment (provider keys removed), isolated working HOME/TEMP, timeout, and process-tree termination (Windows Job Object / POSIX process group), but no filesystem, network or OS privilege isolation. Python can still use filesystem/network/subprocess APIs as the current user. Explicit Docker mode is stronger: network none by default, all capabilities dropped, no-new-privileges, memory/CPU/PID limits and only the run folder mounted. Docker is optional and not bundled. HLNA must not call the default process backend a security sandbox; require genuine OS/container isolation or disable model-written code.

Hardware fit: getting-started recommends qwen3:8b (about 8 GB VRAM or 16 GB RAM) and says qwen3:4b cannot use tools. This is a poor default fit for the known 4 GB VRAM / 16 GB RAM target unless a smaller tested tool-capable model is found. Its verification document reports real Windows 11 tests on RTX 4060 8 GB / 15 GB RAM, including local Ollama, approvals, browser, code and voice; 522 engine tests and desktop typecheck/build reported passing. Useful evidence, but not evidence for our lower-GPU target.

Assessment: excellent approval broker, task/untrusted-content rules, memory and one-loop architecture to reuse or study. Not a whole-app foundation today due alpha, unsigned Windows package, no Linux installer, hardware model requirements and unsafe-by-default code-execution fallback.

### LaRuche — lightweight Rust base, but approval semantics conflict with HLNA's hard security requirement

Inspected current main source at commit 0bbf06ca800b4375ec58aeb2bfb4c033d5b91229. Release v1.7.0 (14 Sep 2026): 13.2 MiB Windows setup EXE, 22.6 MiB Linux DEB; MPL-2.0. Primarily Rust, desktop + node/server, local model providers, SQLite memory, channels, skills, watchers and voice.

Important source findings:
1. PermissionMode::Auto unconditionally allows calls after user deny rules; it is an explicit mode, not a safe default.
2. decision_permission converts unresolved Ask to Allow whenever the tool danger class is Safe. Unknown registry names are defaulted to NiveauDanger::Safe at the call site. New tools therefore need explicit metadata and a default-deny HLNA wrapper.
3. The smart-approval gate can let an auxiliary LLM judge approve an action without human confirmation (VerdictJuge::Approuver -> Autoriser). This conflicts with HLNA ADR-005: authorization must be deterministic and outside the model.
4. When no human approval channel is attached, unresolved actions are auto-authorized by default unless approbation_stricte is enabled. Config says strict approval is off by default; butinage_pont.rs passes autonomous permissive = !approbation_stricte. This is concerning for scheduled/sub-agent contexts.
5. Shell read-only classification relies on string allowlists and checks for a few chaining/mutation characters; it is not a robust command sandbox.
6. The node exposes the whole tool registry through MCP (including shell and file write) and has a separate token/IP firewall. HLNA must trace whether each MCP invocation is tied to the same human consent gate.

Safe adoption would require removing LLM-as-authorizer, making unattended unresolved actions deny, default-denying unknown tools, exact-action human approvals and the same broker across MCP/channels/voice/schedules. This is a security-core replacement, not a small configuration tweak.

Assessment: still the strongest lightweight Rust/Tauri whole-app candidate by feature breadth and installer size, but current approval defaults are materially misaligned with HLNA's security model. Do not select without a verified replacement plan.

### Conduit — strongest desktop trust boundary and workflow-confinement reference; not a complete personal assistant

Inspected source around commit 3271dd42de3d4b6cc2504ddebe48dd95106ec6dc. AGPL-3.0. Latest release v1.0.0-rc.40 (26 Nov 2026): Windows setup 20.2 MiB, Linux DEB 32.7 MiB, AppImage 109.2 MiB. Actively shipping desktop builds. Bundles are not OS-code-signed; updater payloads are Ed25519-signature-verified. Strong Tauri/Rust trust boundary: renderer does not receive provider keys or make provider network calls; Rust owns secrets, persistence and privileged operations.

Permission/execution strengths: MCP consent is fail-closed — only declared read-only tools (or explicit readOnlyHint) run without asking; side-effectful, sensitive and undeclared tools prompt. Scheduled workflow permissions are approved as a set before enabling; edits that widen permissions prompt again; no response within a day denies. Connector side effects show exact arguments and allow editing before approval. Computer actions are typed as program plus argument array, not arbitrary shell strings. Unknown commands ask; shell/interpreter/package runners always ask unless specifically approved; after outside content is read, every command asks regardless of allow rules. Windows workflow commands use a write-restricted token and Job Object; writes are constrained to the workflow folder and network heavily throttled (soft no-network, not a true block). Documented limitations: piped child processes and Windows TLS fail; some compilers such as cargo fail due restricted named kernel objects; users can explicitly opt out of confinement. Artifacts are render-only sandboxed, not general code execution.

Limitations: product is an AI workspace (documents, apps, workflows, research, connectors), not a complete always-on personal assistant with deep memory, voice, broad PC control or native OS actions. Its foundation phases explicitly exclude code execution, memory and skills. AGPL-3.0 requires deliberate source-distribution/compliance review for a derivative. No OS code signing; first-run SmartScreen warning. No native Wayland automation.

Assessment: strongest reference for renderer/Rust trust boundary, key handling, MCP consent, workflow permissions and Windows command confinement. Plausible desktop-shell/workspace base, but adding memory/voice/OS control is substantial.

## Updated candidate ranking — evidence-weighted, not a selection

1. LaRuche — best lightweight complete Rust assistant and packaging; current approval policy needs security-core replacement.
2. Sentient v3 — strongest approval/untrusted-content/task architecture; alpha, unsigned Windows-only installer, no Linux installer, and auto process fallback is not a real sandbox.
3. Conduit — strongest desktop trust boundary, MCP consent and Windows workflow confinement; workspace product, not full assistant; AGPL and no native Wayland control.
4. JARVIS — broad Windows assistant UX; keyboard/browser approval gaps and manual prerequisites.
5. Pan-Agent — compact app with recoverability; approval bypasses in bot and unclassified tools need replacement.

Hybrid remains a hypothesis: LaRuche or Sentient runtime + Conduit-inspired Rust security boundary + Operance-style typed OS adapters (after MCP human-consent fix) + Touri-style isolated coding workspace. Before selecting, calculate replacement and maintenance cost versus a single fork. No source has been copied and no foundation has been selected.


### LaRuche additional API-boundary note (29 November 2026)
Further source inspection found the node binds to 127.0.0.1 by default; LAN binding requires explicit LARUCHE_BIND_LAN=1. The router reflects only localhost/127.0.0.1 origins for CORS. Mutating /api requests are session-cookie guarded only after a user account with a password has been configured; fresh onboarding intentionally leaves this open. GET/HEAD reads pass. MCP routes are exempt from the browser-cookie guard but pass through their own separate opt-in switch, IP allowlist and token-or-loopback policy, with audit logging. This is a reasonable local-first baseline but not sufficient as HLNA's final security boundary: HLNA should authenticate its local IPC/API from first boot, keep loopback-only default, validate Host/Origin/CSRF, and apply one capability broker across UI, MCP, channels, voice and schedules. Do not treat CORS as protection against local processes.

The node's default memory backend is SQLite + FTS5 + semantic embeddings using Ollama nomic-embed-text at localhost; if Ollama is unavailable, the embedder circuit breaker lets recall degrade to FTS5. This is useful but can introduce an additional model-load/embedding workload. HLNA should make embedding model and indexing cadence resource-aware and defer background embedding during gaming/interactive load.


### LaRuche additional source + project-authored security-limit audit (29 November 2026)

The project's own wiki/Security.md explicitly documents several limits that make a secure fork more expensive than the earlier summary suggested:
- Shell/code execution is not sandboxed by default. Tools run in the node process with the user's rights; Docker confinement is opt-in via ESSAIM_SANDBOX_DOCKER=1 and only applies when Docker is available.
- Auto permission mode allows everything not explicitly denied.
- In autonomous contexts (cron, watchers, scouts), an unresolved approval is allowed by default unless strict approval is enabled.
- The blocked-command list uses substring matching and is not a security boundary.
- Forged tool creation and MCP registration can defer execution until later, so they must be treated like execution, not harmless file writes.
- Browser automation inherits the user's logged-in browser sessions; browser eval and DevTools keystrokes can perform actions as the user.
- The permission engine converts unresolved Ask to Allow for tools classified Safe; unknown tool names can be assigned Safe at the call site. The auxiliary LLM judge can approve actions, which HLNA must not inherit.

The project also has positive foundations: loopback binding by default; LAN exposure is explicit; strict localhost CORS; browser mutation routes get a session-cookie guard after account/password setup; MCP has its own opt-in switch, IP allowlist and token-or-loopback gate; server-side schema validation; timeouts/budgets; and visible computer-control indicators with a stop shortcut. However, fresh onboarding intentionally has no password guard yet, GET/HEAD reads pass, and CORS is not protection against local processes.

Updated assessment: LaRuche remains valuable as a feature-rich Rust assistant/runtime and UX reference, but adopting it as the executable foundation requires replacing the authorization core, adding default-on OS/process isolation for untrusted code, hardening local IPC/API authentication from first boot, treating deferred actions as high risk, and ensuring browser/MCP/channel/scheduler routes all share the same broker. This is a substantial security refactor. The app should not be selected merely because it is complete or fast.


### Sentient desktop-control scope clarification (29 November 2026)

The desktop node is not a general mouse/keyboard control adapter in the inspected v3 source. The nodes protocol exposes screen.capture and other device capabilities; the desktop node is the local app's own paired node. NodesConfig defaults camera_requires_approval=true and allow_desktop_screen=true, so screenshot capture is gated by approval. The inspected tool set includes browser control and terminal, but no equivalent to LaRuche's general computer tool for native OS UI interaction was found. If Sentient is the foundation, HLNA still needs the Windows UIA/WGC adapter and KDE Wayland portal adapter described in DESKTOP_AUTOMATION_ADAPTER_AUDIT.md. This is additional integration work, but a well-contained module rather than a reason to reject Sentient.


### Sentient swarm approval-path caveat (29 November 2026)

A further source audit found a significant exception to the otherwise strong shared approval loop:
- Task-service documentation explicitly says swarm tasks skip approval and start processing immediately.
- The swarm worker calls the common agent loop with use_approvals=false and source="task".
- The worker's select_tools() builds its tool list from every registered tool in the plugins selected by the generated worker plan. It excludes disabled/blocked tools and the task plugin, but does not filter tools by Risk or require a human approval for each action.
- The worker call supplies no additional policy callback. The main run-loop still applies its origin/untrusted-content checks, and the second-look logic can flag outbound actions, but the ordinary approval broker is not invoked for these calls.
- This means a generated swarm plan can potentially expose side-effectful plugin tools without a user approving the swarm plan or each exact action. It must be treated as a critical approval gap until proven otherwise.

Required HLNA remediation if using Sentient: make swarm workers read-only by default; require an explicit user-approved plan and a tool/risk allowlist; ensure all writes/sends/exec actions are returned to the main attended loop for exact-action approval; never let the planner choose privileged tools without a deterministic policy check.

Regular task runs are different: the task's plan is approved before execution, and the loop still holds Ask-rule/open-home actions and untrusted-content sends. However, use_approvals=false means the plan-level consent is broader than a per-call broker grant. Inspect how closely runtime tool calls are bound to the approved plan before reusing this path.


## Moltis and IronClaw — additional candidate audit (29 November 2026)

See [MOLTIS_AND_IRONCLAW_FOUNDATION_AUDIT.md](MOLTIS_AND_IRONCLAW_FOUNDATION_AUDIT.md).

- Moltis (MIT) is a broad Rust assistant runtime with Ollama, voice, memory, browser, MCP, channels, scheduling and a separate GPUI desktop app. The inspected release has Windows server binaries but no Windows desktop client. Its default sandbox auto-selection can degrade to restricted-host or no sandbox; HLNA must fail closed. Strong runtime candidate, not a complete Windows desktop base.
- IronClaw (MIT OR Apache-2.0) has a sophisticated Reborn architecture with default-deny grants, exact-invocation approvals, capability leases and durable recovery, plus Ollama and Windows MSI. It is a CLI/WebUI rather than native desktop. Its current Reborn sandbox crate states that the production process-sandbox constructor is not wired. Strong security-architecture reference, possible runtime candidate after validation.

Neither replaces the need for HLNA-owned policy enforcement and desktop automation adapters. No source reuse decision made.


## Additional whole-product candidate — Hermes Agent / Desktop (30 November 2026)

Repository: https://github.com/NousResearch/hermes-agent  
License: MIT.  
Inspected revision: `4b8866474cc77db7ae114af514ef0f7bf4fac236`.

Hermes now merits high-priority comparison as a Windows-first desktop/runtime candidate. It has an Electron + React desktop, shared Python agent runtime, local Ollama/LM Studio/llama-server support, browser/voice/MCP/memory/cron/messaging/plugin capabilities, and a bundled Windows MSIX that includes Python, Node and dependencies. MSIX requires Windows 11 22H2+; its source installer supports Windows 10 with a more involved bootstrap. Current Linux desktop release publication is not established.

Its approval workflows are broad and include per-tool untrusted-MCP approvals, unattended-context handling, and timeout-is-not-consent. However, its security policy explicitly identifies OS-level isolation as the only boundary against adversarial LLM output. Default terminal execution is host-side; terminal-only isolation does not cover Python code execution, MCP subprocesses, plugins, hooks or skills. Whole-process wrapping needs Docker/Compose or NVIDIA OpenShell. Thus Hermes is a strong desktop/runtime and approval-UX candidate, not an HLNA security kernel.

**Next step:** compare its real Windows package size, first-run experience, idle resource profile, gateway IPC, and all execution routes against LaRuche. Require an HLNA-owned broker and fail-closed sandbox before any adoption. Full audit: [HERMES_AGENT_DESKTOP_FOUNDATION_AUDIT.md](HERMES_AGENT_DESKTOP_FOUNDATION_AUDIT.md).
