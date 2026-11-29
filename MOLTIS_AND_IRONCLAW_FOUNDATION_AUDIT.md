# Moltis and IronClaw — New Foundation Candidate Audit

Research update: 2026-11-29

This source-level screening adds two substantial Rust assistant projects to HLNA's comparison. Neither is selected and no code is copied.

## Executive result

1. **Moltis** — MIT Rust personal-agent server with a broad feature set, Ollama, voice, memory, browser automation, MCP, channels and scheduling. It has a separate native GPUI desktop client. The Windows release includes the daemon but not a Windows desktop client. Its automatic sandbox selection can fall back to restricted-host or no isolation, and its default approval model is primarily command classification rather than a universal exact-action capability broker.
2. **IronClaw** — MIT OR Apache-2.0 Rust assistant with Ollama, Windows MSI, WebUI, default-deny authorization, exact-invocation approvals, capability leases and durable recovery. It is not a native desktop shell. Its current Reborn sandbox crate explicitly says the Docker/script execution machinery has no production constructor.

Both deserve serious consideration as runtime and architecture sources, but neither is a drop-in HLNA desktop application.

## 1. Moltis

Repository: https://github.com/moltis-org/moltis  
License: MIT.  
Latest release observed: 20261023.01, published 2026-10-23.  
Inspected source revision surfaced by GitHub code search: 8a12400dc10551dfb9a6b568414b91a343ef2d5d.

### Product breadth and architecture

Moltis is a Rust personal-agent server, not merely an agent framework. Its README describes an agent loop and provider registry; Ollama and local model support; persistent sessions, SQLite memory, full-text/vector recall and project context; browser automation; voice; MCP stdio and HTTP/SSE; skills, hooks, plugin integrations and channel adapters; cron scheduling; sub-agent delegation; and a native desktop client.

The server is a large Rust workspace (README describes 59 modular crates and roughly 270K Rust lines). Key crates cover gateway, tools, providers, agents, chat, sessions, memory, browser, voice, MCP, skills, channels, cron, auth, vault and network filtering. The desktop app is a separate GPUI Rust workspace that communicates with a running daemon over a shared protocol/client crate. It is not a Tauri application.

This provides a large amount of existing feature code, but the scale itself may create a long-term maintenance burden if HLNA forks it deeply.

### Windows and packaging

The latest release includes a Windows x64 daemon/server executable (about 181.6 MB), Linux packages, AppImages and macOS packages. It also includes a Linux/macOS desktop client release, but no Windows desktop client artifact. The desktop workspace enables Wayland and X11; the Windows server executable must not be mistaken for a shipped Windows desktop client.

Moltis could be a backend/runtime source behind a separately built HLNA shell, but it is not a complete ready-to-install Windows desktop foundation at the inspected release. Release assets include checksums and signature/attestation-related files, which are useful operational references.

### Security and permissions

The tools crate includes approval modes Off, OnMiss (default) and Always; command security levels Deny, Allowlist (default) and Full; layered tool allow/deny policy for global, provider, agent, channel group, sender and sandbox contexts; a command-approval manager and broadcaster; hard-coded dangerous command patterns that still require approval even when general approval is disabled; process-tree ownership; and timeout/output limits.

OnMiss is better than unconditional auto-execution, but the approval model is primarily shell-command classification and configured allowlists. It does not establish a universal typed capability broker covering browser, filesystem, messaging, MCP, schedules, plugins and native desktop actions. Policy is principally by tool name/context, while command approval evaluates shell text. HLNA would still need one broker for every side effect, with approvals bound to exact structured arguments, destinations, identities and changed state.

Moltis documents useful channel restrictions: unapproved senders are held, operator access is separate from bot access, shared/unknown chats lose tools and private context, and channel-bound sessions are treated conservatively.

### Sandbox caveat — important

The README says commands run in sandboxed containers, but docs/src/sandbox.md documents the actual automatic backend chain:
1. Apple Container on macOS;
2. Podman;
3. Docker;
4. Restricted Host (environment clearing and resource limits, no filesystem isolation);
5. none/host (no isolation).

Therefore, a fresh Windows install without Docker cannot be assumed to receive container isolation from the default auto mode. The docs explicitly state Docker is supported on Windows. The WASM backend is an explicit alternative but cannot execute arbitrary shell commands; it is not a full process-sandbox replacement.

HLNA must not inherit automatic degradation to host execution. It must configure a fail-closed backend, provision a genuine isolation runtime, or disable arbitrary shell execution until isolation is available.

### Assessment

**Role:** Serious Rust assistant runtime and feature-source candidate; not currently a complete Windows desktop foundation.

**Strengths:** Broad feature set, MIT license, Ollama, modular Rust architecture, native client, release integrity practices, channel authorization and many integrations.

**Blockers:** No Windows desktop client artifact at inspected release; separate daemon/client lifecycle; automatic sandbox can degrade to no isolation; approval policy is not a universal exact-action authority system; substantial codebase and maintenance footprint.

## 2. IronClaw

Repository: https://github.com/nearai/ironclaw  
License: MIT OR Apache-2.0.  
Latest release observed: ironclaw-v1.4.1, published 2026-09-29.  
Inspected Reborn source revision: b0b999d96781516ee05e6ba961d6f3ead900da96.

### Product and packaging

IronClaw provides a Rust CLI/server with a browser WebUI, local configuration and encrypted credential store. Its inspected release includes a Windows x64 MSI (about 58.7 MB), PowerShell installer, Windows update artifact and archive. Windows starts the WebUI in the foreground with ironclaw serve; macOS/Linux can install and start a background service. It is not a native desktop shell.

The LLM layer supports Ollama and OpenAI-compatible endpoints, alongside cloud providers. The product describes local encrypted data, no hidden telemetry, routines/triggers, web gateway, MCP, dynamic WASM tools and persistent hybrid memory.

### Architecture

The current Reborn architecture has a strong separation:
- Products own UX and transports.
- Loops own agent behavior.
- Kernel boundary owns authority, recovery and side-effect mediation.
- Substrates own reusable primitives.

Enforced dependency layers and architecture tests prevent product surfaces and agent loops from directly dispatching privileged effects. The loop requests effects through host ports; the kernel CapabilityHost mediates them.

The workspace separates contracts, substrates, runtime lanes, kernel, loops, products and app composition. It has distinct crates for authorization, approvals, capabilities, runtime policy, trust, resources, process management, WASM, MCP, filesystem, network and secrets.

This is one of the strongest security-oriented architecture patterns found so far and maps closely to HLNA's desired owned broker.

### Authorization and approval model

The Reborn design includes default-deny grant matching; exact-invocation consent records; invocation fingerprints; capability leases with bounded scope; durable approval/denial records; host-owned authorization and policy resolution; durable run leases, checkpoints, event/audit records and restart recovery; and origin gates for interactive, scheduled, channel and other invocation origins.

Approval is not merely a UI prompt: it becomes a fingerprinted capability lease that the execution membrane can check. This is a much stronger reference for HLNA than command regex classification.

### Critical implementation gap: process sandbox is not wired for production

The current crates/lanes/ironclaw_sandbox/src/lib.rs explicitly documents that three production paths reach the crate but none executes a sandboxed process. It states there is still no production backend constructor for system.process_sandbox.run; the Docker/CA machinery and script lane have no production constructor.

The README's security claims describe WASM and Docker sandbox capabilities, but the current Reborn architecture is undergoing a major refactor. The presence of sandbox crates and plan validation is not evidence that a packaged production binary can execute untrusted processes through that lane today.

Until a production constructor is wired and exercised, HLNA must not treat IronClaw as providing a ready-to-use process sandbox. It remains a strong broker and architecture reference.

### Product and integration fit

IronClaw's WebUI can provide a usable interface, but HLNA would still need a native desktop wrapper and Windows/Linux lifecycle integration. Its architecture is deliberately modular but extensive. HLNA branding, desktop automation, screen awareness, voice UX, Windows UIA/WGC and KDE Wayland portals would require substantial integration.

The current Windows installer is an advantage and the dual permissive license avoids the AGPL decision. That does not automatically make it the lowest-effort route.

### Assessment

**Role:** Strong architecture reference for an HLNA-owned authorization kernel and durable agent runtime; possible backend candidate after a focused proof-of-fit.

**Strengths:** MIT OR Apache-2.0, Rust, Ollama, Windows MSI, WebUI, default-deny grants, exact-invocation approvals, capability leases, architecture enforcement and durable recovery.

**Blockers:** No native desktop shell; process sandbox production path explicitly unwired; large evolving architecture; substantial HLNA product integration remains custom.

## 3. Comparative implications

| Requirement | Moltis | IronClaw |
|---|---|---|
| License | MIT | MIT OR Apache-2.0 |
| Rust runtime | Yes | Yes |
| Existing assistant features | Very broad | Broad, server/WebUI oriented |
| Ollama | Yes | Yes |
| Windows server installer/binary | EXE | MSI + installer |
| Native Windows desktop client | Not in inspected release | No; WebUI |
| Linux native desktop client | GPUI client | WebUI |
| Exact action authorization | Not established as universal | Core architecture designed for it |
| Process sandbox | Container/WASM; auto can degrade to restricted/host | Reborn production process-sandbox constructor absent |
| Voice | Built-in providers | Reborn feature parity indicates TTS/STT gaps |
| Memory | SQLite, vector + FTS | Hybrid vector + FTS |
| Browser/MCP/channels | Broad built-in support | MCP/channels and web tools |
| Main integration risk | Unsafe sandbox fallback and Windows desktop gap | Incomplete sandbox wiring and large moving architecture |

## 4. Updated working recommendation

Do not select a foundation yet. The strongest emerging combination may not be one whole application:

- **Whole assistant runtime:** compare LaRuche, Moltis, Sentient and Goose/oi-kit; retain IronClaw as a serious alternative if its Reborn runtime proves production-ready for required capabilities.
- **Authorization kernel:** HLNA-owned Rust capability broker, informed by IronClaw's exact-invocation leases, Plumbq's deterministic policy and Sentient's provenance/taint/untrusted-content model.
- **Desktop shell:** continue evaluating a Windows-first native shell that supervises a local backend and later supports Linux portal adapters. Do not force Tauri if a mature existing shell materially improves delivery.
- **Sandbox:** fail-closed OS/container/WASM tiers; no silent host fallback. Validate real Windows and Linux isolation before enabling arbitrary model-written code.
- **Desktop automation:** separate OS adapters (Windows UIA/WGC; KDE Wayland portals/libei/PipeWire).

Next: review Moltis and IronClaw code boundaries more deeply and revise the weighted matrix. A focused proof-of-fit should compare packaged Windows chat/Ollama/tool approval/session persistence and idle resource use before selecting a foundation.

No source code has been copied. No licensing decision or foundation selection has been made.
