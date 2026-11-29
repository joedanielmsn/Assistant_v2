# Hermes Agent / Hermes Desktop Foundation Audit

**Repository:** https://github.com/NousResearch/hermes-agent  
**Inspected revision:** `4b8866474cc77db7ae114af514ef0f7bf4fac236`  
**License:** MIT  
**Audit date:** 2026-11-30  
**Scope:** Windows-first product fit, desktop/runtime packaging, local-model support, approvals, unattended execution, and security boundaries.

## Executive assessment

Hermes Agent is a significant new candidate because it is not merely a CLI agent: it now has a native Electron + React desktop application, a large cross-platform agent runtime, a Windows-native install path, a bundled Windows MSIX desktop distribution, Ollama/local-model support, MCP, browser/computer-use capabilities, voice, messaging, cron, memory, and a mature plugin ecosystem.

Its desktop architecture is particularly relevant to HLNA's fresh-install objective. The bundled Windows package carries Python 3.14, Node, and supported dependencies; it does not clone a checkout or build the runtime on first launch. The desktop shell launches the bundled headless agent and talks to it through a JSON-RPC/WebSocket gateway. This could save a great deal of product/UI/runtime integration work.

However, Hermes explicitly documents that **the operating system is the only security boundary against an adversarial LLM**. Its approval gate, output redaction, allowlists, and scanners are in-process heuristics, not containment. The default terminal backend runs directly on the host. A separate terminal backend can sandbox shell/file tools, but that still does not contain Python code execution, MCP subprocesses, plugins, hooks, or skill loading. Whole-process isolation requires Docker/Compose or NVIDIA OpenShell. This is not an out-of-the-box match for HLNA's no-extra-prerequisites, local-first, fail-closed security requirements.

**Position:** Strongest new Windows desktop/runtime candidate to investigate further; not a safe drop-in HLNA foundation. More promising as a product shell and reusable runtime than as HLNA's security kernel.

## 1. Product and architecture

Hermes Desktop is a native Electron application with a React renderer. It uses the same Hermes Agent runtime as the CLI and gateway:
- Electron owns lifecycle, native filesystem/Git/window capabilities, and a narrow preload bridge.
- React owns the desktop routes, panes, interaction state, and chat transcript.
- A headless `hermes serve` process exposes a JSON-RPC/WebSocket API through `tui_gateway`.
- Shared transport code is used by Desktop and the browser dashboard.
- The bundled app runs its agent payload directly from packaged resources. User data remains outside the app bundle.
- If the bundled runtime is damaged/unusable, the app reports the problem rather than silently adopting arbitrary PATH executables or a system Python installation.

The desktop feature set includes streaming chat and tool activity, structured tool summaries, side-by-side previews, file browser, voice, provider/model/tool settings, credentials, onboarding, and update support. The runtime adds broad agent tools, MCP, browser automation, memory, cron, messaging integrations, skills/plugins, and local/cloud model providers.

This is a real application rather than a thin webview around a chatbot. It is worth a deeper UX and feature-completeness comparison with LaRuche and the other desktop candidates.

## 2. Windows packaging and fresh-install fit

Hermes has two distinct Windows distribution paths that must not be confused:

### Bundled desktop MSIX / App Installer

- The published desktop package is a signed Windows MSIX/App Installer distribution (x64 and ARM64).
- It includes Python, Node, supported dependencies, and prebuilt interfaces.
- It does not clone a source checkout or build the base runtime on first launch.
- Updates are managed by Windows App Installer or Microsoft Store, according to the package owner.
- The documented MSIX requirement is Windows 11 22H2 or later (build 22621). Windows 10 source-installer support does not imply MSIX support.
- The desktop app and runtime are updated together as a bundled payload.

This is a strong match for the desired non-developer install experience, subject to Windows version and signing/distribution considerations.

### Source/bootstrap installer

The PowerShell installer supports native Windows 10/11 without WSL, Cygwin, or Docker. It installs a managed Python runtime and dependencies, clones a checkout, and provisions Git/uv and other prerequisites. It can optionally build the desktop app. This is more operationally involved and is not the same as a prebuilt self-contained desktop package.

### Linux

The desktop README describes Linux AppImage/deb/rpm packaging commands, but the current release matrix publishes Windows and macOS packages; Linux AppImages are built as unpublished diagnostic artifacts on canary tags. That does not yet establish a supported, polished CachyOS desktop release path. This is a material gap for HLNA's later Linux requirement.

## 3. Local model and resource fit

Hermes documents native Windows support for local Ollama, LM Studio, and llama-server. It supports local and remote model providers and includes a broad feature/plugin ecosystem.

The packaged runtime is substantial: Python 3.14, Node, many Python dependencies, browser tooling, native Windows dependencies, and a desktop Electron shell. The bundled install solves prerequisites but is not necessarily lightweight. No comparable measured idle-RAM, cold-start, CPU, or GPU benchmark was found in this source audit. We must not infer runtime efficiency from language choice or feature count.

For HLNA, a future benchmark should compare:
- cold start and idle RAM with no model loaded;
- CPU wakeups and background polling;
- browser/voice disabled vs enabled;
- Ollama local inference while desktop is idle;
- GPU impact of screen-awareness/computer-use features;
- disk footprint and update size.

Hermes's bundled desktop also includes a large ecosystem that HLNA may not need. A fork could trim features, but that can create long-term divergence and update-merging costs.

## 4. Approval system: useful, but not a security boundary

Hermes has a notably elaborate approval system:
- dangerous-command detection and hardline blocks;
- user deny rules and permanent/session allowlists;
- optional auxiliary LLM "smart" reviewer;
- approval prompts through CLI, TUI, gateway platforms, plugin transports, and MCP elicitation;
- scoped approval choices such as once, session, and always;
- gateway approval queues with timeout/cancellation handling;
- unattended-context detection for cron and other non-interactive runs;
- explicit tests asserting that silence/timeouts are not consent.

For MCP, the configuration supports an `untrusted` server trust tier. Write-capable calls require user approval through the normal approval surface; the prompt can grant once, for the current session, or always for that tool. The default trust tier is `full`, so HLNA would need to set all external MCP servers to untrusted by default. YOLO mode and approvals-off settings can bypass these prompts.

For unattended work, the documentation states that spend-limit approvals which cannot be answered in cron or one-shot contexts are refused. The approval context also explicitly marks cron as unattended. This is a better default than a system that silently allows unresolved prompts in background work.

But Hermes's own security policy is unambiguous: approval gates and pattern scanners are in-process heuristics, not boundaries. Shell is Turing-complete and can bypass string-pattern checks. Its security posture is not a universal typed capability broker that mediates every OS side effect. Tool allowlists are useful controls, but they do not contain malicious code executing in the agent process.

## 5. Security boundary and sandbox limitations

Hermes explicitly documents two isolation levels:

### Terminal-backend isolation

A non-default backend can run terminal commands inside Docker, a remote host, or a cloud sandbox. File tools are routed through that terminal contract and are confined by the selected backend.

However, terminal-only isolation does **not** confine:
- the Python code-execution tool, which spawns a host subprocess;
- MCP subprocesses;
- plugin code;
- hook handlers;
- skills imported into the agent interpreter.

### Whole-process wrapping

The documented stronger posture wraps the entire agent process tree in Docker/Compose or NVIDIA OpenShell. That can apply a shared filesystem, network, process, and inference policy across shell, code execution, MCP, plugins, hooks, and skills.

This is a real security model, and the project is unusually explicit about it. But Docker or OpenShell introduces additional runtime/setup requirements and does not meet HLNA's desired default of a safe, self-contained fresh install. The default local terminal backend is host execution.

### HLNA implication

Do not inherit Hermes's default execution posture. If selected:
1. Disable host terminal, arbitrary code execution, and untrusted plugin/skill loading until an OS-enforced sandbox is active.
2. Do not treat approval prompts, string scanners, or MCP trust labels as containment.
3. Prefer an HLNA-owned capability broker for native OS actions.
4. Package a supported sandbox runtime or provide a safe reduced mode; never silently fall back to host execution.
5. Separate local user authority from remote/gateway caller authority; use per-caller capabilities rather than treating every authorized caller as equally trusted.

## 6. Reuse assessment

| Component | Assessment | HLNA treatment |
|---|---|---|
| Electron + React desktop shell | Strong candidate | Compare directly with LaRuche/Tauri; reuse/fork only after UI and lifecycle review |
| Bundled Windows MSIX runtime | Strong packaging reference | Study build pipeline and payload ownership |
| Agent loop, provider abstraction, local Ollama | Strong feature candidate | Evaluate reuse vs maintenance divergence |
| Browser, voice, messaging, cron, memory | Broad reusable feature set | Selectively reuse behind HLNA interfaces |
| MCP integration and per-server trust | Useful | Default external servers to untrusted; retain explicit per-tool approval |
| Approval UI and gateway transport | Strong UX/flow reference | Do not treat as security boundary; integrate with HLNA broker |
| Default host terminal backend | Not acceptable as HLNA default | Disable or replace |
| Docker/OpenShell whole-process isolation | Strong security concept | Evaluate packaging/prerequisite cost; not assumed available |
| Linux desktop distribution | Not release-proven in current matrix | Requires separate CachyOS packaging validation |

## 7. Integration and maintenance risks

Hermes is a large, fast-moving product with a broad plugin catalog and multiple execution surfaces. Forking the whole application would give HLNA a substantial feature base but also inherit:
- a Python-first agent runtime and dependency manager;
- Electron/React desktop architecture rather than a Rust-centred Tauri core;
- an active upstream release cadence and frequent compatibility changes;
- a large optional feature surface to audit and maintain;
- a security model that assumes operator-selected OS isolation for adversarial input.

Selective component reuse may be more sustainable than a full fork, but the desktop shell and gateway are closely integrated with the Hermes runtime. Reusing the desktop alone would still require implementing a compatible backend protocol. Reusing the entire runtime would reduce that work but increase the security and divergence burden.

The next investigation should inspect the current Windows release workflow, exact bundle size/update behavior, desktop gateway IPC authentication, tool registry coverage, and whether the desktop can be reduced to a small branded client without retaining unnecessary platform integrations.

## 8. Updated candidate position

Hermes Agent / Desktop enters the shortlist as a **high-priority Windows-first product candidate** because it already has a polished native desktop, bundled Windows runtime, local model support, and an extensive feature set.

It does **not** replace the need for an HLNA-owned security kernel. Its own security policy explicitly says in-process approval is not a boundary and recommends OS-level wrapping for untrusted inputs. Its default host terminal posture is incompatible with HLNA's desired safe-by-default behavior.

Current overall direction remains modular:
- select the best desktop shell/runtime for feature delivery and user experience;
- keep permissions, capability grants, provenance, and audit under HLNA ownership;
- package a real OS-enforced sandbox or run in a safe reduced mode;
- keep Windows and CachyOS release quality as independent acceptance criteria.

No source code has been copied into Assistant_v2. No foundation has been selected.
