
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


## Addendum — Windows-first validation (29 November 2026)

The user clarified that development will probably begin on Windows because the CachyOS machine is temporarily unavailable. The first proof-of-fit is therefore Windows-first. Linux/CachyOS remains a required target, with its hands-on validation deferred until access returns.

### Interpreter Workstation: more concrete Windows evidence

Further source inspection found:
- The current CUA platform gate registers the driver for Windows, macOS, and Linux.
- The platform description explicitly identifies Windows UI Automation for Windows and X11 plus accessibility for Linux.
- Windows calls are routed through a dedicated Windows UI Automation provider.
- The repository contains Windows-specific CUA smoke tests and Windows VM workspace scripts.
- The inspected package.json reports public version 0.2.270, Node >=22 <23, pnpm >=9 <11, and a build path involving Bun, Rust/Cargo, Git submodules, and downloaded runtime assets.

**Interpretation:** Workstation is a credible Windows-first whole-app candidate, especially for computer use and its policy/approval architecture. It is not a low-friction drop-in: the build/runtime stack is sizeable. Its Linux computer-use path is explicitly X11-oriented; this does not establish native Wayland support.

### Goose / oi-kit version pin candidate

The inspected Goose workspace manifest reports workspace version 1.61.0, Rust minimum 1.95.0, and Apache-2.0 licensing. The oi-kit-agent crate manifest reports 0.1.0-alpha.16 and pins matching internal oi-kit crates at that alpha version. Treat this as an actively evolving alpha API: pin an exact repository revision and validate the host integration before depending on it. The Rust minimum is compatible in principle with the user's previously reported Rust 1.98 environment, but that does not replace a Windows build check.

### Updated decision sequence

1. Windows-first launch, Ollama chat, harmless tool, exact approval, changed-argument reapproval, cancellation, session reopen, and installer path.
2. Compare real adaptation effort and dependency footprint across Pan-Agent, Workstation, and oi-kit.
3. Defer Linux packaging and desktop-control validation until CachyOS access returns; then distinguish X11/XWayland from native Wayland explicitly.

No foundation is selected by this addendum. No application code has been merged into HLNA.


### Pan-Agent: Windows-first and approval details

The current GitHub mirror README describes native Windows PC control through user32 and documents NSIS/MSI installers around 25–30 MB. It also warns that releases are unsigned and may trigger SmartScreen or Defender warnings. This is a meaningful first-install friction point for HLNA's non-developer target, even though the packaging itself is compact.

The approval-system manual clarifies that the 103 regex patterns classify **shell commands** into Safe, Dangerous, and Catastrophic. Dangerous calls pause for a user modal; Catastrophic commands are blocked by default. The approval store is session/tool/argument-associated and waits on a cancellable context. The manual explicitly calls this a safety net rather than a security boundary. It should therefore be treated as a useful existing guardrail, not as HLNA's complete capability-based permission system.

The security model explicitly states that the local API has no authentication, any local process can call it, credentials are stored in plaintext .env files with restrictive OS permissions, and arbitrary local code execution is outside the threat model. It also notes that bot conversations bypass interactive approval. These are not necessarily disqualifiers for evaluating its existing app, but HLNA must not inherit these assumptions without a separately designed and verified trust boundary.

**Current Pan-Agent assessment:** still a strong Windows-first whole-app candidate because of its Tauri/React shell, Go backend, native Windows PC-control implementation, Ollama-compatible provider path, and compact installer. The biggest blockers remain the unauthenticated local API, limited approval semantics, unsigned Windows distribution, and canonical-source verification. GitLab remains declared upstream; the inspected GitHub repository is the mirror used for CI/releases. The canonical GitLab source has not yet been independently compared file-for-file.


## Addendum — deeper Windows-first source review (29 November 2026)

### Interpreter Workstation
- Official v0.2.264 release points to source commit `e22af82b1ff32fb61f4c827e091733d28626bf03`; release notes describe Windows/Linux distribution, signed Windows installers, checksums, SBOM and build attestations.
- README confirms the app installs and launches the exact checksummed OIX release pinned by the app, while sharing the OIX home with terminal tooling.
- First-launch documentation confirms workspace selection, model/provider setup including Ollama, and OS permission prompts.
- Policy documentation describes a single approval queue and grants scoped by owner, capability, workspace, window/session and target; per-agent permission only narrows global permission ceilings.
- Windows UI Automation has a dedicated CUA implementation/test path. Linux documentation still points to X11/accessibility; native Wayland remains unknown.
- Build requirements are Node 22, pnpm 9, Bun, Rust/Cargo and Git submodules, plus downloaded pinned runtime/assets. Official install is easy; modifying/building the source is not.
- This moves Workstation ahead on policy design and Windows release confidence, but does not settle resource footprint or Linux requirements.

### Goose / oi-kit
- At `c546eaa1cd02696e4cd628e203df51429e158175`, workspace metadata is version 1.61.0, Rust 1.95 minimum, Apache-2.0; `oi-kit-agent` is `0.1.0-alpha.16`.
- The public oi-kit README describes an ordered operation state machine and host-provided `SessionLoader`, `EffectHandler`, and `MachineSession` persistence interfaces.
- Approval is optional. The host must implement `ToolApproval` and insert `ToolApprovalOperation`; the operation supports allow, deny, and ask decisions and pauses while confirmations are pending.
- Cancellation drops the running future and finalizes pending tool responses, but documentation explicitly warns that this cannot undo external actions or stop blocking work already started.
- A first-party Ollama provider exists in `crates/oi-kit-providers/src/ollama.rs`.
- The API is alpha-versioned and fast-moving. It is the best Rust embedding boundary, but not a complete HLNA foundation by itself.

### Pan-Agent provenance
- Canonical GitLab source was attempted but was inaccessible from the research environment. File-for-file comparison against the GitHub mirror remains outstanding.
- No claim is made that the mirror is identical to canonical GitLab at the inspected revision.

### Updated short conclusion
Workstation currently has the strongest documented permission architecture and verified Windows release process. Pan-Agent remains the closest match to HLNA's desired Tauri/React stack, but its unauthenticated local API, plaintext credential file, limited approval semantics, unsigned Windows installers and unresolved canonical source are significant blockers. oi-kit remains the best embeddable Rust runtime, with more host implementation work and alpha API risk.

**Next gate:** compare only Workstation and Pan-Agent as whole-app Windows candidates using official releases first; keep oi-kit as the architecture fallback. Do not begin a broad source fork or merge code until a focused proof confirms local Ollama, tool approval, changed-argument reapproval, cancellation, persistence, and installer behavior.


## Addendum — installer sizes and revised Pan-Agent security/recovery review (29 November 2026)

### Release size and freshness
- Interpreter Workstation v0.2.270 (29 Nov 2026): Windows installer asset 793.1 MiB; Linux DEB 765.8 MiB and AppImage 921.1 MiB. Its build downloads pinned OIX, pdfcpu and Qwen ASR assets. Exact size attribution remains unverified.
- Pan-Agent v0.6.6 (30 Apr 2026): Windows NSIS 21.6 MiB, MSI 24.8 MiB; Linux DEB 26.4 MiB. Official docs warn that Windows SmartScreen/Defender can flag unsigned builds.
- Goose v1.61.1 (26 Nov 2026): Windows setup 155.9 MiB; useful as a standalone comparison, not proof of oi-kit embedding size.

### Pan-Agent security and recovery update
- Current source includes internal/secret/ with platform OS-keyring support and HMAC redaction; internal/recovery/ action receipts/snapshots/reversers; and internal/taskrunner/ durable tasks.
- The History UI has reversible and audit-only lanes, but the recovery design explicitly treats browser form submissions as audit-only and may downgrade large/unsupported snapshots to audit-only.
- The local API disables authentication on loopback by design. The security manual treats loopback binding as the security boundary, says not to bind externally, and acknowledges prompt-injection/exfiltration limitations.
- This is a more mature privacy/recovery story than the initial audit suggested, but it does not protect against arbitrary local processes and is not a complete capability security model.
- Profile provider keys are still resolved from profile environment files in gateway code; inspect exact file ACLs and secret lifecycle before making claims that all secrets are in OS keyring.
- Detached .sig release assets are not equivalent to Authenticode-signed Windows executables. The project still warns of SmartScreen/Defender false positives.
- Public desktop release v0.6.6 dates to 30 Apr 2026. Current source activity is not the same as a fresh stable release.

### Revised next gate
Pan-Agent is now the first lightweight candidate to audit deeply, subject to canonical GitLab verification. Workstation remains the policy/provenance reference but its near-800 MiB installer conflicts with HLNA's lightweight goal. Before choosing Pan-Agent, trace the Windows path from tool dispatch through approval and execution to journal/recovery, and confirm whether current GitLab source matches the GitHub mirror. No application code has been changed.


## Addendum — Pan-Agent approval and recovery source trace (29 November 2026)

- Desktop chat calls executeToolCall, which gates only terminal, filesystem, code_execution, browser and interact. Approval records retain session ID, tool name and exact arguments; the call waits for approval before dispatch. A new call gets a new approval ID.
- The classifier has explicit branches for terminal, code_execution, filesystem and browser. interact uses the default Safe classification while still being in the gated set; improve the label/decision semantics if adopting.
- Other registered tool names are not in the fixed gatedTools set and are dispatched directly in the desktop chat loop. A global default-deny policy is required before HLNA exposes more tools.
- The messaging-bot runAgentLoop bypasses executeToolCall and directly dispatches tool calls; source comment explicitly calls this auto-approval. Do not carry this behavior into HLNA unattended workflows.
- code_execution's temporary directory and timeout are not proof of an OS sandbox. Treat it as host command execution unless independently isolated.
- Recovery endpoints are wired through gateway routes; gateway lazily constructs Journal, Snapshotter, Registry and Handler. The recovery system is real, but reversibility varies by action family; browser forms and SaaS actions are audit-only, and unsupported/large snapshots may be audit-only.
- Middleware validates Host/Origin and supports optional bearer auth, but default loopback operation is unauthenticated. This is not protection against arbitrary local processes.
- Exact receipt coverage across every mutating tool remains a required audit item; do not infer it from the presence of journal and reverser packages.

**Revised gate:** Pan-Agent can be the leading lightweight candidate for a proof-of-fit only after enumerating every tool and tracing its approval and journal path. Keep the Workstation policy architecture as reference. No code copied or merged.


## Addendum — Pan-Agent complete tool-surface audit (29 November 2026)

The current GitHub mirror main snapshot is 14555a81eb1bba3b02a42173ff2a44c077b9500e. The README identifies GitLab as canonical and GitHub as the mirror, but GitLab could not be fetched during this audit; parity remains unverified.

The Go registry contains 24 named tools: browser, clarify, code_execution, cron, filesystem, image_gen, interact, keyboard, memory, mouse, ocr, screenshot, session_search, skill_curator, skill_manage, skill_review, skills_list, skill_view, terminal, todo, tts, vision, web_search, and window_manager. Only terminal, filesystem, code_execution, browser and interact are in the desktop chat's gatedTools set. This leaves Windows keyboard/mouse/window manipulation, screen capture/OCR, persistent memory, cron scheduling, skill mutation and network/provider tools outside the approval round-trip. Any registered name outside the fixed set dispatches directly.

interact itself is gated but receives the classifier's default Safe level because Classify has no interact-specific branch. Standalone keyboard/mouse/window_manager are direct OS-control tools and are not gated. The settings list marks all registry tools enabled, while its toggle handler returns 501 Not Implemented; it is not a functional permission boundary. The messaging-bot loop continues to bypass the approval path.

Recovery supports receipts/reversers for filesystem write/delete, shell, browser forms and SaaS API actions, but the inspected keyboard, mouse, window manager, screenshot/OCR, memory, cron and skill-management handlers do not demonstrate journal receipt creation. Browser forms/SaaS and unsupported snapshots can be audit-only. Do not assume all actions are journaled or reversible.

The GitHub mirror's current main HEAD is still the 30 Apr 2026 commit; v0.6.6 is the latest public release. The README says Phase 13 is in progress, but the Phase 13 design file says planned/design-only/no implementation as of 26 Apr 2026. This discrepancy needs clarification from maintainers before adoption. No application code has been copied or changed.

**Conclusion:** Pan-Agent remains a useful candidate and low-footprint reference, but it is not safe to adopt as-is. A default-deny capability policy, operation-level risk classification, a separate unattended policy, actual tool-disable controls, end-to-end journal receipts, stronger local process boundary, and verified canonical-source parity are required before it can pass HLNA's foundation gate.


## Addendum — Interpreter Workstation package size attribution (29 November 2026)

Workstation v0.2.270 Windows installer: 831,623,816 bytes (~793.1 MiB). Source audit confirms Windows excludes Qwen ASR bundling (Windows voice uses Moonshine), so the large installer is not explained by a bundled Qwen model. The build pins OIX rust-v0.0.65; the corresponding Windows x64 OIX package archive is 249.7 MiB compressed and includes the runtime package's binaries and Codex support structure. The installer also includes pdfcpu, JS REPL, browser-extension relay, simple-interface runtime and their dependencies, plus Electron app assets.

A bootstrap installer could defer OIX/auxiliary runtime downloads until first use, reducing initial installer size but not total downloads or installed disk footprint. Removing OIX would mean replacing the agent runtime, not just trimming packaging. No measured slim package exists yet. Keep Workstation as a policy/runtime reference rather than the lightweight default candidate.


## Addendum — Pan-Agent desktop tool exposure versus backend capability (29 November 2026)

Frontend and gateway source trace:
- desktop/src/screens/Chat/Chat.tsx sends messages, stream=true and optional session_id to /v1/chat/completions. It does not include a tools array.
- internal/gateway/chat.go accepts an optional Tools array in chatRequest and passes it to Client.ChatStream.
- internal/llm/client.go serializes the supplied Tools array as-is; it does not auto-populate the registry.
- /v1/tools and the /tools slash command list registered tools, but the catalog does not add schemas to the LLM request. The tool-toggle handler is 501 Not Implemented.
- Therefore 24 registered names are not proof that the stock desktop chat currently exposes all 24 to the model. The backend approval flaw remains relevant to API callers that supply tool definitions: only five names are gated, and other registered names dispatch directly.
- runAgentLoop currently passes nil tool definitions, but its direct-dispatch code would bypass executeToolCall if a provider nevertheless returned tool_call events.

Use three separate terms in future reviews: registered/catalogued tools, tools supplied by a client, and tools actually dispatched. The earlier audit's broad phrase "main desktop chat exposes all registered tools" should not be used.


## Addendum — Goose Desktop and oi-kit re-evaluation (29 November 2026)

Goose is a separate whole-app option as well as the source of oi-kit. Current v1.61.1 (26 Nov 2026) ships a Windows setup of 155.9 MiB. The desktop shell is Electron + React, with a Rust Goose CLI backend over ACP. It supports Ollama, local inference, MCP extensions and a broad provider ecosystem.

Its tool inspection pipeline is substantially richer than Pan-Agent's fixed five-name approval allowlist. However, GooseMode defaults to Auto, and new sessions default to auto; Auto mode explicitly allows all tools. HLNA must force Approve/SmartApprove by default and remove or restrict Auto. The built-in Computer Controller extension is disabled by default and documented for macOS Peekaboo automation, not Windows. CLI default features include telemetry and OpenTelemetry; PostHog is opt-in, but HLNA should compile telemetry features out entirely.

oi-kit-agent remains alpha.16 and requires the host to supply persistence, effects, tool handlers, policy and UI. It is a strong Rust integration route, but not a complete HLNA application.

**Updated candidates:** Pan-Agent whole app (lightweight, security work required); Goose Desktop whole app (more mature ecosystem, Electron and default-mode/telemetry changes required); Interpreter Workstation whole app (strong permission design, very large installer); Goose oi-kit embedded in HLNA Tauri (Rust-native, substantially more integration work). No foundation selected.


## Addendum — Pan-Agent stock desktop chat gap changes its foundation status

The stock desktop UI does not include tool definitions in its chat request; the gateway only forwards caller-supplied definitions and does not generate them from the registry. The /v1/tools endpoint returns a catalog, not schemas, and the UI toggle route is 501. Consequently, Pan-Agent's registered tools are not currently available to normal desktop chat through the standard tool-call path. It remains valuable as a source for Tauri/React patterns and Windows-native Go automation, but should no longer be treated as the first-choice unmodified whole-app foundation.

A plausible reuse blend is Goose Desktop or oi-kit as the single agent/permission engine, with selected Pan-Agent Windows keyboard/mouse/window/screenshot/OCR handlers exposed through a constrained MCP server. This would preserve Pan's small native automation components while letting Goose enforce approval. Do not run two agent loops or two permission queues.


## Expanded candidate audit — 29 November 2026

The previous Goose-first direction is reopened because the user explicitly prioritizes a better final product over preserving earlier architecture choices.

### New material findings
- **Sentient** documents a single agent loop shared by chat, scheduled/triggered tasks, subagents, proactivity and voice. Its architecture includes per-tool risk functions, optional policy refusal, approval decisions, role-specific model routing, OS keychain secrets, SQLite/FTS/vector memory, a global stop control, and browser rules that prevent typing passwords/card values/one-time codes. Its verification file records Windows 11 real-PC flows on 15 GB RAM and RTX 4060 8 GB using local Ollama Qwen3 8B. It is alpha, Electron/Python, AGPL-3.0, and the inspected README says signed prebuilt Windows downloads are forthcoming. Target-hardware performance is unproven.
- **Conduit** provides a genuine Tauri/Rust alternative with local-only provider enforcement, Ollama, keychain-backed secrets, SQLite, MCP consent/supervision, agents, scheduled tasks, workflows and an approval inbox. v1.0.0-rc.40 is unsigned and AGPL-3.0-only. Its computer-use feature is primarily folder-confined command/file work, not full mouse/keyboard control.
- **Personal Jarvis / Dodaios** has broad assistant capabilities and a documented safe/monitor/ask/block policy. Its computer-use docs say Windows/macOS/Linux X11, explicitly refuse Wayland, and require a vision-capable tool model. Exact source policy and build audits remain open. Current repo README says Apache-2.0; releases through 1.6.0 retain MIT.
- **Monaw** documents layered permission profiles, app/path grants, approval tickets, MCP policy, and sandbox modes. Docker enforce mode fails closed; advisory host modes are not filesystem/network isolation. It is Windows-focused and Electron/Python.
- **NOVA** has a documented bundled Windows installer with DPAPI, user-mode install and data-retention uninstaller, but the repo has a small public footprint and its real security boundary is unverified.

### Updated source-audit priority
Advance Sentient, Conduit, Personal Jarvis/Dodaios, Goose Desktop and Goose oi-kit to the same source-level gate. Keep Monaw as a Windows security reference, Pan-Agent as selective automation source, NOVA as packaging reference, and Interpreter Workstation as a policy/runtime reference. This is a research priority, not a foundation decision.

### Required checks before selection
Trace all tool-dispatch paths including scheduled/background/channel tasks; default-deny unknown tools; exact-argument approval and changed-argument invalidation; journal coverage and reversibility; code/terminal isolation and fail-closed behavior; browser and desktop-control boundaries; secret storage, local API auth, renderer isolation and telemetry; Ollama tool-calling/small-model performance; cancellation and persistence; Windows fresh-install footprint; CachyOS packaging and Wayland capabilities; and every relevant license.

No code has been copied or merged. HLNA_v3 remains untouched. Full evidence is recorded in CANDIDATE_EXPANSION_AUDIT.md.


## LaRuche source audit — 29 November 2026

LaRuche is a serious new Tauri/Rust candidate: 17 Rust packages, Rust agent engine, SQLite/FTS memory, Ollama/llama.cpp, browser extension, scheduling/missions/watchers, 89 tools and native Windows computer control. The repository reports 741 workspace tests/CI. v1.7.0 installer assets are about 13.2 MiB Windows NSIS, 19.5 MiB MSI and 22.6 MiB Linux DEB. MPL-2.0. The latest published release is dated 14 Sep 2026; main branch is newer, so release/source parity is unresolved.

Source audit confirms a permission engine and action-specific approval patterns, but also found critical policy gaps:
- Actual chat approval is in the Butinage bridge, not AbeilleRegistry::executer.
- The MCP server calls AbeilleRegistry::executer directly, bypassing the chat approval broker. The CLI does too. Registry execution enforces disabled_tools and argument validation, not the approval policy.
- MCP token authentication is opt-in and false by default. When off, local processes can invoke the MCP tool surface, including shell.
- smart_approvals defaults on; the auxiliary model can authorize a flagged action without a human. approbation_stricte defaults off; unresolved unattended actions may execute when no human is reachable.
- Approval persistence is by pattern class, not exact arguments/target/session.
- Shell runs on the host unless Docker is explicitly enabled; execute_code always launches host Python. Timeouts/process cleanup are not isolation.
- Auto permission mode exists and allows tools broadly; must not be offered as HLNA default.
- Computer control has good anti-self-approval and physical-mouse handoff guards, but its uniform NeedsApproval plus pattern-class memory is not exact-action approval.
- Windows accessibility support is explicit; native Wayland support is not established.

This makes LaRuche a high-potential source and likely the best lightweight Tauri/Rust product candidate, but not safe to adopt unchanged. HLNA would need one universal policy broker used by every tool entry point (chat, MCP, CLI, scripts, background work and channels), exact-action approvals, strict unattended behavior, no LLM authorization, strong code isolation and default-on local endpoint authentication.

Other newly identified candidates (xopc, Thoth, SenClaw, Nekko Agent, zanto) are recorded in CANDIDATE_EXPANSION_AUDIT.md as exploratory references.


### LaRuche Linux/Wayland dependency correction

The inspected Cargo.lock pins enigo 0.6.1 and xcap 0.9.8. enigo is declared without its optional Wayland/libei features; the lockfile includes X11 dependencies but no Wayland/libei backend. XCap's Wayland capture path is marked incomplete. Therefore the current Linux desktop-control build is X11-based, not native Wayland. On CachyOS KDE Wayland, XWayland apps may be reachable but native Wayland apps and reliable screen capture are not established. A portal/libei backend must be separately implemented and tested.


## Third-wave source audit — 29 November 2026

JARVIS (MIT) is a broad Windows-only Tauri/Rust/Python personal assistant with 99 tool specs, Ollama, voice, memory, agents, browser/computer control and workflows. Its own 14 Nov manual report tested 50 real requests: 39 passed, 6 partial and 5 failed (two due to unconfigured connectors). It has no installer and requires Git/Python/Node/Rust/VS Build Tools. Central permission decisions are used by chat and Live Voice, and external-agent requests are forced to Ask. However type_text, press_keys, clipboard_set and web_click have default auto risk and are missing from the permission capability map. web_type only becomes send_data_out after a private read. This is a material safety gap in the keyboard/browser action layer. Strong UX reference, not safe foundation unchanged.

Operance (MIT) is a typed deterministic action engine with schema validation, closed registry, risk tiers, policy, audit/undo and a KDE Wayland adapter. Fedora KDE Wayland is the only verified release target; Windows/macOS are scaffolds. MCP calls pass through validation/policy, but the MCP control tool operance.confirm_pending directly executes the pending plan. An MCP caller can therefore confirm its own pending action unless human-origin confirmation is proven separately. It is a specialist Wayland action-layer reference, not a complete assistant. CachyOS must be tested.

Touri (Apache-2.0) is a Tauri/Rust/Bun/React persistent coding-agent manager. It provides workspace-write approvals, optional rootless container machines, per-thread MCP tokens, opt-in computer control with kill switch, browser takeover and secure short-lived single-use file grants. It is not an Ollama-first general assistant. Reuse for an isolated coding-agent subsystem, not the core.
