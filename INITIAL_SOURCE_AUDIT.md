
# HLNA v3 — Initial Source Audit

**Date:** 29 November 2026  
**Stage:** 1 — Foundation selection  
**Status:** First source pass completed; deeper validation still required

## Executive result

The first source-level pass does not justify selecting a foundation yet. It does justify changing the shortlist:

1. **Pan-Agent** — strongest immediate Tauri/React + Go whole-app reuse candidate, but its documented security model and Linux desktop-control limits require serious review.
2. **Interpreter Workstation** — strong complete-workstation candidate, particularly for scoped permissions, agent identity, durable goals, and one execution choke point; Electron and build/runtime complexity are its main costs.
3. **Goose / oi-kit** — strongest embeddable Rust agent-runtime candidate; it offers a clean way to own HLNA's UI and data model, but HLNA must build the surrounding product and enforce its own policy.

Personal Jarvis and Nod remain useful feature/security references. They are not currently leading foundation candidates.

## 1. Pan-Agent

**Inspected:** README, Go module manifest, SECURITY.md, security model, Phase 12 design, and Linux platform notes.

### Reusable strengths
- Existing Tauri v2 + React/Vite desktop UI and Go sidecar.
- Ollama and llama.cpp-compatible provider support.
- SQLite/FTS5 conversation persistence.
- Existing tool catalogue, profiles, skills, scheduling, browser automation, and messaging.
- A described trust-first layer: action journal, recovery/reversers, redaction, durable task runner, and cost budgets.
- Packaged releases for Linux and Windows.

### Adoption blockers and risks
- The project identifies its GitHub repository as a mirror and GitLab as the source of truth. The canonical GitLab source still needs direct inspection.
- Linux computer control uses X11 XTest/EWMH and requires X11/XWayland; pure Wayland is not supported.
- The local API has no authentication. Any local process can call it.
- API keys are stored in plaintext .env files with restrictive filesystem permissions rather than encrypted at rest.
- The documented threat model excludes arbitrary local code execution and multi-user isolation.
- The 103-pattern approval model is mainly a command classifier, not a complete capability system. Its own security notes acknowledge prompt-injection limitations and subtle exfiltration risks.

**Interpretation:** Pan-Agent may save the most initial UI/backend work, but HLNA cannot simply inherit its security and platform assumptions. A safe integration likely needs a private authenticated host boundary, OS-backed credential storage, narrower tool capabilities, and an honest Wayland feature set.

## 2. Goose / oi-kit

**Inspected:** oi-kit agent README, operation guide, hello-world example, Ollama provider source, and recent Goose release notes.

### Reusable strengths
- Ordered operation/state-machine architecture.
- Typed synchronous/asynchronous tools and dynamic tool providers.
- App-defined session type, loader, effect handler, and persistence.
- Event streaming and cancellation.
- Reusable subagent, turn-limit, compaction, and tool-operation components.
- First-party Ollama provider implementation in the Goose codebase.
- Goose can also run as a subprocess behind another application via ACP.

### Critical caveat
The oi-kit agent README explicitly says tool execution does not require approval by default. A host must place ToolApprovalOperation before tool handlers and implement the ToolApproval policy. This is a clean extension point, not a ready-made HLNA permission center. The hello-world shell example is intentionally unsandboxed and must not be copied into a product.

The API is actively evolving, so pin an exact release and avoid relying on undocumented internals.

**Interpretation:** oi-kit is the best candidate if we want an HLNA-owned Tauri/Rust host and are willing to build the host services around a reusable agent engine. It reduces the amount of agent-loop code we write, but it does not eliminate product integration work.

## 3. Interpreter Workstation

**Inspected:** README, package.json, durable Goals documentation, overlay/computer-use architecture, and recent release information.

### Reusable strengths
- Clear separation between OIX runtime/provider/harness and Workstation shell/policy/tooling.
- Durable thread-bound Goals that survive UI reconnects and context compaction while the OIX process and persisted home remain available.
- Structured approval identity with agent, thread, window, workspace, capability, and target scope.
- Per-agent permissions narrow global ceilings; they do not expand them.
- One shared tool execution choke point for built-in and app-managed MCP tools.
- Apache-2.0 source with explicit third-party dependency/license inventory and release provenance.

### Costs and unknowns
- Electron desktop host, not Tauri.
- Build requires Node 22, pnpm, Bun, Rust, Git, and submodules; it pins and downloads OIX plus other runtime assets.
- This is a substantial project with many subsystems. Adapting it may be as substantial as adopting it.
- Need to verify native Linux Wayland behavior on CachyOS KDE and measure idle/runtime resource use.

**Interpretation:** Workstation deserves a real whole-app proof-of-fit. Its policy and approval architecture is notably aligned with HLNA, but the Electron/runtime footprint may be a meaningful trade-off.

## 4. Personal Jarvis and Nod

The current Personal Jarvis project describes persistent specialist agents, per-agent memory, routines, a local wiki, voice, browser/computer use, plugins, and risk-based approval. Its current README identifies the PersonalJarvis organization and states Apache-2.0; older releases may have different licensing. Treat it as a feature reference unless a small module is clearly separable and license-verified.

Keep Nod as a security design reference: server-side policy, secrets outside model context, untrusted external content, and clear authorization. Its full stack is not the default HLNA foundation.

## 5. What remains unproven

- Native Wayland desktop control and capture on the target machine.
- Exact-argument approval and capability scoping for every tool.
- Cancellation of child processes and external actions.
- Fresh-install packaging without user-installed developer prerequisites.
- Resource use on 16 GB RAM / 4 GB VRAM.
- License compatibility of transitive dependencies, bundled binaries, submodules, and model assets.
- Whether Pan-Agent's canonical GitLab source matches the inspected GitHub mirror.

## 6. Focused proof-of-fit matrix

| Check | Pan-Agent | Goose / oi-kit | Interpreter Workstation |
|---|---|---|---|
| Local Ollama chat | Existing support; verify pinned build | First-party provider code; verify host setup | Local provider support; verify pinned OIX |
| Harmless tool call | Existing tools | Host registers typed tool | Existing tool layer |
| Exact approval | Existing patterns/modal; verify scope | Host must implement approval operation | Structured approval model documented |
| Changed arguments require new approval | Must inspect implementation | Must implement and test | Structured target-scope grants; verify behavior |
| Cancellation | Inspect task/tool/child-process behavior | Runtime cancellation exists; test subprocesses | Inspect OIX/Workstation stop path |
| Session persistence | SQLite/FTS5 | Host supplies session storage | OIX persisted home and thread state |
| Wayland | X11/XWayland only per docs | Host OS integrations still to design | Unknown; must test |
| Fresh install | Packaged desktop releases | Host packaging required | Official Linux/Windows releases exist |
| Build complexity | Go + Node + Rust | Rust host + chosen runtime | Node + pnpm + Bun + Rust + submodules + OIX |

## 7. Next work

1. Inspect Pan-Agent's canonical GitLab repository and compare relevant files with the mirror.
2. Pin Goose/oi-kit to a release and inspect exact crate manifests, APIs, and test coverage.
3. Run Interpreter Workstation on a supported Linux environment and verify Wayland behavior and resource use.
4. Build one shared minimal proof for all three candidates.
5. Update the weighted rubric with evidence, unknowns, and explicit disqualifiers.
6. Select one foundation and one fallback; only then begin product integration.

**No application code has been changed or merged as part of this audit.**
