# HLNA — Source Reuse and Provenance Register

**Purpose:** Record what HLNA borrows, from where, under what license, and how it is integrated. This file must be updated before code is copied, vendored, or distributed.

## 1. Rules

For every adopted component:
1. Record authoritative upstream (not merely a mirror).
2. Pin exact commit/tag and inspection date.
3. Verify license at that revision and for the exact paths.
4. Audit submodules, bundled assets, models, generated files, and transitive dependencies separately.
5. Record exact source paths and local modifications.
6. Record integration method: copy, vendor, library dependency, subprocess, API, or protocol.
7. Preserve notices and comply with redistribution obligations.
8. Record tests/validation and known limitations.
9. Record how to update or replace the component.

A repository-level license does not automatically cover every asset, model, submodule, or dependency.

## 2. Candidate register

| Project | Candidate role | Current status | Key checks |
|---|---|---|---|
| Row-Bot v5.4.0 | Complete personal assistant with adaptive learning, approvals, MCP, managed llama.cpp/Ollama, local voice, browser, computer use and channels | User-approved foundation direction (30 Nov 2026); exact v5.4.0 tag and commit verified; pinned LICENSE/NOTICE confirm Apache-2.0 plus third-party notices; no source copied | Audit uv/npm locks, bundled/model/optional assets and installer payload; remove install-count reporting; replace CUA Driver (MIT, PostHog endpoint); 32K Agent Mode and 4GB VRAM fit; Windows WebView2 provisioning; universal broker and OS sandbox; lazy background services; CachyOS KDE Wayland packaging |
| BotPsy-0.8B | Small local function-calling model | Conditional model-only candidate; Apache-2.0; not selected | Q4/Q8 GGUF integration, thinking mode, llama.cpp endpoint probe, real 4GB GPU fit, English quality, no personal/sensitive data, low-risk-only scope |
| PicoClaw | Ultra-light Go agent backend, channels, MCP, cron and procedural self-evolution | Backend contender; not selected | Mandatory Rust ToolApprover hook, sanitized process-hook environment, exec child-process gap, cron/MCP routes, latest activity Aug 2026, actual RAM and v1.0 maturity |
| Athen | Lightweight Rust/Tauri whole-assistant runtime | Whole-app finalist; not selected; latest release/main activity observed 24 July 2026 | Maintenance cadence, exact-action approval routes, Windows AppContainer, Ollama fit, idle/active footprint, feature gaps |
| Pan-Agent | Complete Tauri/React + Go desktop/backend | Whole-app finalist; not selected | Canonical GitLab source, security hardening, API boundary, Wayland, packaging, license |
| Goose / oi-kit | Embeddable Rust agent runtime | Runtime finalist; not selected | Crate stability, approval operation, cancellation, storage integration, Ollama, license |
| Interpreter Workstation | Complete Electron workstation + OIX runtime | Whole-app finalist; not selected | Wayland, resource footprint, build chain, OIX pinning, workspace/approval policy, dependency licenses |
| Nod | Security and computer-use reference | Design reference | License, trust boundaries, secret handling, telemetry defaults, Wayland |
| Personal Jarvis | Specialist agents, routines, voice, knowledge | Feature donor | Exact repository identity, revision-specific license, separability, dependency coupling |
| SenClaw | Rust/local-first patterns | Watchlist | Maturity, license, platform support, maintainers |
| sherpa-onnx | Offline voice engine | Optional candidate | Engine and model licenses, language quality, footprint, packaging |
| Screenpipe | Screen capture/context | Not core; optional only | Current license, commercial redistribution, privacy, Wayland, CPU/RAM/GPU impact |
| Browser Use | Browser automation | Candidate for comparison | License, isolation, browser support, resource use, integration surface |
| Taurus AI Shell / Zanto | Experimental Rust/Tauri patterns | Reference only | Maturity, maintenance, security, exact licenses |


| Sinapsis | Deterministic cross-session learning design | Archived; design reference only | No code reuse planned; adapt model-free pattern detection concepts |
| DreamCycle | Guarded memory/training/evaluation lifecycle | Optional advanced-learning reference | Alpha, PostgreSQL/pgvector and optional heavy LoRA stack; not core |

## 3. Initial integration policy

- Do not combine entire candidate applications.
- Select one desktop shell, one agent execution engine, one canonical memory store, one permission engine, and one primary browser engine.
- Prefer stable APIs and process boundaries where they reduce coupling.
- Keep adapters small and testable.
- Avoid copying code when a maintained library/API is sufficient.
- Avoid adding a dependency merely because it has an attractive feature list.
- Do not import a component whose license cannot be confidently understood.

## 4. Per-component record template

### [Component name]
- Upstream URL:
- Canonical source confirmed:
- Commit/tag:
- Inspection date:
- License at pinned revision:
- Additional asset/model/dependency licenses:
- Exact paths reused:
- Integration method:
- Local modifications:
- Runtime dependencies:
- Security boundary:
- Platform limitations:
- Validation performed:
- Notices required:
- Update strategy:
- Replacement strategy:
- Decision and rationale:

## 5. Known licensing cautions

- HLNA project licence selected: Apache-2.0. See [LICENSING_POLICY.md](LICENSING_POLICY.md). This does not relicense third-party components.
- Row-Bot v5.4.0's exact LICENSE and NOTICE have been verified at commit `29f38e47f76e41ba86e866b5d91454f4fd4899c1`. Its NOTICE and CUA Driver manifest declare separate terms; see [ROW_BOT_V5_4_0_SOURCE_AUDIT.md](ROW_BOT_V5_4_0_SOURCE_AUDIT.md).
- The frontend npm lockfile includes MPL-2.0, OFL-1.1 and CC-BY-4.0 dependencies in addition to permissive licences; preserve their texts and attribution.
- The optional WhatsApp bridge's nested lockfile includes `libsignal` under GPL-3.0 and Sharp/libvips packages under LGPL-3.0-or-later. Do not bundle it into the main distribution without a separate component-level licensing decision and compliance plan.
- The install-count service is to be removed; its own lockfile contains LGPL-3.0-or-later and MPL-2.0 dependencies. The separate Railway relay is not assumed to be part of the desktop distribution.

- Pan-Agent: confirm canonical upstream and the exact license at the selected revision; do not rely solely on a mirror.
- Personal Jarvis: disambiguate similarly named repositories and inspect license history.
- Screenpipe: current source licensing has been reported to differ from older MIT releases. Confirm current terms and commercial redistribution rights before any use.
- Open Interpreter and Nod: inspect all selected components and dependencies; do not infer that every submodule or bundled asset shares the top-level license.
- sherpa-onnx: separately review model weights, voice assets, and language data.
- Browser automation projects: inspect browser binaries, drivers, and transitive packages.

This register is not legal advice. If a license creates material uncertainty for a distributed product, pause adoption and obtain appropriate review.


## 6. Initial source evidence — 29 November 2026

### Pan-Agent
- GitHub mirror: https://github.com/Euraika-Labs/pan-agent
- Stated source of truth: https://git.euraika.net/euraika/pan-agent
- Inspected mirror revision reference: 14555a81eb1bba3b02a42173ff2a44c077b9500e (verify against canonical GitLab before adoption).
- Inspected files: README, go.mod, SECURITY.md, security model, Phase 12 design, Linux platform documentation.
- License stated by mirror: MIT; verify at canonical upstream and pinned revision.
- Risks: unauthenticated localhost API, plaintext .env credentials, limited threat model, X11/XWayland-only Linux PC control.

### Goose / oi-kit
- Upstream: https://github.com/aaif-goose/goose
- Inspected source revision reference: c546eaa1cd02696e4cd628e203df51429e158175.
- Inspected files: oi-kit agent README, operations guide, hello-world example, Ollama provider implementation.
- Project license: Apache-2.0; verify crate-specific manifests/notices at pinned revision.
- Risks: approvals are optional and must be added by host; APIs evolve; example shell is unsandboxed.

### Interpreter Workstation
- Upstream: https://github.com/openinterpreter/interpreter-workstation
- Inspected files: README, package.json, docs/goals.md, docs/overlay-architecture.md.
- Recent release inspected: v0.2.264 (26 November 2026), with Linux and Windows assets.
- Project source license: Apache-2.0; docs CC BY 4.0; pinned submodules, runtime binaries, and models retain their own terms.
- Risks: Electron host, Node/pnpm/Bun/Rust/submodule build surface, OIX runtime pinning, native Wayland capability not yet verified.


## 7. Deeper source inspection — Windows-first follow-up (29 November 2026)

### Interpreter Workstation — strengthened whole-app candidate
- Upstream: https://github.com/openinterpreter/interpreter-workstation
- Official release inspected: v0.2.264, release commit `e22af82b1ff32fb61f4c827e091733d28626bf03` (26 November 2026).
- Additional current-main source inspection reference: `10cae6fbe462468f82474b6bd03ca6b75530bf38` (used for policy/source searches; pin the exact release commit before any adoption).
- License: Apache-2.0 for project source; project documentation CC BY 4.0. Pinned submodules, OIX runtime, models, and dependencies retain their own licenses.
- Relevant inspected paths/docs:
  - `README.md` — shell/runtime ownership split, OIX pinning, shared home, build requirements.
  - `docs/overlay-architecture.md` — one approval queue; structured grant key includes owner, source kind, server, capability, workspace path, window session, and target scope; per-agent permissions narrow global ceilings.
  - `docs/releases.md` — official build provenance, Authenticode signing, SHA256 sums, SBOM and GitHub attestations.
  - `server/routes/agent.ts`, `src/ipc.ts` — host and access boundaries to inspect further before adoption.
  - CUA driver and Windows-specific smoke-test paths identified through source search; Windows UI Automation is an explicit implementation target.
- Windows evidence: public official releases are published for Windows and Linux; release page identifies Windows artifacts and provenance. First-launch flow supports workspace selection, provider/model profile selection (including Ollama), and OS permission prompts.
- Build burden: Node 22, pnpm 9, Bun, Rust/Cargo, Git submodules, and downloading pinned OIX plus other runtime assets. This is not a lightweight source build.
- Security/policy assessment: best documented structured approval design among the current whole-app finalists. Its approval queue and target-bound grants are useful patterns; still inspect actual enforcement paths and denial parity before treating it as a security guarantee.
- Platform caveat: Windows UI Automation is supported. Linux computer-use documentation identifies X11/accessibility; native Wayland remains unproven.
- Current assessment: most complete policy/workspace/Windows distribution candidate; Electron and dependency footprint remain meaningful costs.

### Goose / oi-kit — exact embedding boundary inspected
- Upstream: https://github.com/aaif-goose/goose
- Inspected revision: `c546eaa1cd02696e4cd628e203df51429e158175`.
- Workspace version at that revision: `1.61.0`; Rust minimum `1.95.0`; workspace license Apache-2.0.
- `oi-kit-agent` crate version: `0.1.0-alpha.16`; its related oi-kit crates are pinned to matching alpha versions.
- Relevant inspected paths:
  - `crates/oi-kit-agent/README.md` — ordered operation/state-machine API, session loader/effect handler, tool providers, approvals, cancellation and compaction.
  - `crates/oi-kit-agent/src/tool_approval.rs` — `ToolApprovalOperation`, `Allow`/`Deny`/`Ask`, persisted confirmation messages and pause while approvals are pending.
  - `crates/oi-kit-providers/src/ollama.rs` — first-party Ollama provider implementation.
  - `crates/oi-kit-agent/Cargo.toml` — crate dependency and feature surface.
  - Root `Cargo.toml` — workspace Rust minimum and Apache-2.0 license.
- Important semantics: approvals are optional; tool execution is allowed unless the host explicitly inserts and implements `ToolApprovalOperation`. This is a strong extension point, not a ready-made HLNA permission center.
- Cancellation caveat: the state machine drops the active future and finalizes pending tool responses, but the docs explicitly warn that dropping a future cannot undo external actions or stop blocking work already started. HLNA must own subprocess cancellation, process-tree cleanup, and compensation for external effects.
- API maturity: oi-kit is alpha-versioned and actively evolving. Pin the revision and crate set; do not rely on Goose application internals as stable public APIs.
- Current assessment: best Rust embedding candidate if HLNA accepts building its own UI, persistence adapter, host services, permission policy, tools and packaging.

### Pan-Agent — canonical-source check status
- The GitHub project README identifies GitLab as the source of truth and GitHub as the CI/release mirror.
- Direct access to the canonical GitLab project was unavailable during this pass, so no file-for-file canonical comparison was completed.
- Do not treat mirror-only evidence as final provenance verification. Before adoption, obtain a canonical source snapshot or maintainer-confirmed commit mapping and compare the security, approval, Windows tools, and packaging paths.
- Existing mirror evidence remains: MIT stated license; Tauri v2/React + Go; native Windows user32 PC-control; unsigned Windows NSIS/MSI packages; unauthenticated localhost API; restrictive-permission plaintext .env credentials; X11/XWayland-only Linux PC control.
- Current assessment: remains the closest architectural fit and potentially quickest base, but the security boundary and provenance questions are not resolved.

### Comparative implication
- Workstation leads on ready-made structured workspace/agent permissions and verified Windows release process.
- Pan-Agent leads on matching the desired Tauri/React shell and compact Go-backed app, but requires substantial security remediation and canonical provenance verification.
- oi-kit leads on clean Rust runtime embedding and explicit host ownership, but leaves more product assembly to HLNA.
- No foundation selected. No code copied or vendored.


## 8. Installer and release reality check (29 November 2026)

### Direct GitHub release asset measurements
Release metadata was queried directly for the latest public releases. Sizes below are uploaded asset sizes, not installed disk footprint.

| Project / release | Windows installer | Linux package | Notes |
|---|---:|---:|---|
| Interpreter Workstation v0.2.270 (29 Nov 2026) | **793.1 MiB** EXE | 765.8 MiB DEB / 921.1 MiB AppImage | Very large bundled distribution; exact size breakdown not yet established |
| Pan-Agent v0.6.6 (30 Apr 2026) | **21.6 MiB** NSIS / 24.8 MiB MSI | 26.4 MiB DEB / 99.3 MiB AppImage | Much lighter installer; unsigned; Windows Defender false-positive/SmartScreen friction documented |
| Goose v1.61.1 (26 Nov 2026) | 155.9 MiB setup EXE | 134.1 MiB DEB / 137.8 MiB Flatpak | Full app is larger than a runtime-only embed; CUDA ZIP 391.4 MiB |

The Workstation repo explicitly downloads and pins OIX, pdfcpu and Qwen ASR runtime assets as part of its distribution build. The exact contribution of each asset to the 793 MiB Windows installer has not yet been measured; do not assume the entire difference is model weights without inspecting the release manifest or unpacked package.

### Workstation installer implications
- Current public release observed: v0.2.270, published 29 Nov 2026; Windows EXE is 793.1 MiB.
- Official packaging includes a pinned OIX release and bundled runtime assets, enabling a more turnkey fresh-install experience.
- This is a major download/storage burden for a user on a modest machine or constrained connection. It conflicts with HLNA's resource-efficient, lightweight preference unless assets can be split into optional downloads without breaking runtime guarantees.
- Workstation is still strongest on policy architecture and release provenance, but no longer the obvious recommendation as HLNA's end-user base.

### Pan-Agent update — prior assessment needs refinement
- Current README and source search show a later Trust-First substrate than the earlier audit described:
  - internal/secret/: OS keyring wrapper and HMAC-SHA256 deterministic redaction.
  - internal/recovery/: action journal, snapshots, reversers, and recovery API.
  - internal/taskrunner/: durable task runner with CAS/heartbeat reaper.
  - Phase 12 includes session cost budgets and a History UI with reversible/audit-only lanes.
- Important qualification: Phase 12 design document still labels Phase 12 IN PROGRESS and says Go backend WS#1–4 implemented while frontend/WS#5 was pending at the design document's date. Changelog v0.6.0 later records UI work shipping. Some journal/recovery functionality is implemented, but this does not mean all tool families are fully reversible.
- Security documentation explicitly states that loopback binding is the security boundary and auth is disabled on 127.0.0.1 by design. It also acknowledges prompt-injection and exfiltration limits in agent tools. Do not describe it as safe against arbitrary local processes.
- Secrets are no longer accurately summarized as simply plaintext .env: OS keyring/HMAC work exists. However, provider key resolution still reads profile env files in gateway code; inspect exact write/read and ACL behavior before adoption.
- Windows release assets include detached .sig files for NSIS/MSI, but the official README still describes the desktop application as unsigned and warns of Defender false positives. Detached asset signatures must not be confused with Windows Authenticode code signing.
- Latest public desktop release remains v0.6.6 (30 Apr 2026), despite ongoing main-branch development visible in source. Release cadence/stability is a risk compared with Workstation's frequent current releases.

### Updated assessment
- Pan-Agent now offers a compelling low-footprint product substrate and more of HLNA's desired trust/recovery features than previously credited. It deserves a renewed first-place contender for the lightweight foundation.
- Workstation remains strongest on current official release process, structured target-scoped permissions and turnkey integrated runtime, but the 793 MiB installer is a significant product mismatch.
- Goose/oi-kit remains the clean Rust-runtime route if neither whole app meets HLNA requirements.
- No candidate selected; no source copied.


## 9. Pan-Agent execution and recovery path audit (29 November 2026)

### Approval path verified in source
- The desktop SSE chat path calls executeToolCall; the explicit gatedTools set currently contains terminal, filesystem, code_execution, browser and interact. These calls create an approval record containing the exact session, tool name and argument JSON, emit approval_required, wait for the user decision, then dispatch. A fresh call creates a fresh approval ID, so changed arguments do not inherit a previous approval.
- approval.Classify has tool-specific handling for terminal, code_execution, filesystem and browser. The interact tool is gated but falls through the classifier's default Safe result; the approval wait still occurs because it is in gatedTools, but the displayed level/summary may be misleading.
- Any tool name not in gatedTools goes directly to dispatch in the desktop chat path. The classifier's unknown-tool Safe fallback is not a global permission policy. Before adoption, enumerate every registered tool and classify each by read/write/network/OS-control capability; require explicit default-deny policy for unknown or newly added tools.
- The messaging-bot runAgentLoop explicitly bypasses executeToolCall and dispatches tool calls directly, with a code comment that bots auto-approve because they have no interactive approval UI. HLNA should not inherit this behavior; unattended integrations need a separate constrained policy and must not silently auto-approve.
- code_execution uses a temporary working directory and a 30-second context timeout, but it launches a real interpreter/shell. The word sandboxed in its tool description must not be treated as an OS sandbox or isolation boundary.

### Recovery path evidence and limits
- Recovery HTTP endpoints are mounted by gateway routes. recovery_handlers.go lazily creates Journal, Snapshotter, Registry and Handler; the registry includes filesystem, shell, browser-form and SaaS reversers.
- Journal.Record HMAC-redacts payloads before persistence. Recovery data is not merely a UI mock: the DB journal, handler, routes, reverser registry and history UI are present.
- The source/design describes filesystem snapshots for supported writes/deletes, shell receipts with pattern-based reversers, and browser/SaaS actions as audit-only. Unsupported or oversized snapshot operations may also become audit-only.
- The current repository search surfaced the intended internal task layer as the journal writer, but exact end-to-end coverage of every mutating tool still needs a call-site audit. Do not assume every action type produces a receipt until tested against concrete tool handlers.

### Local API boundary nuance
- Middleware validates Host and Origin and supports optional bearer auth via PAN_AGENT_AUTH_TOKEN. Default loopback mode has no authentication, consistent with the documented single-user local trust model. This mitigates some browser-origin/rebinding cases but does not authenticate arbitrary local processes.

### Current conclusion
Pan-Agent is now the leading lightweight whole-app candidate for the next Windows source proof, but it is not production-ready for HLNA without a default-deny capability policy, removal of bot auto-approval, tool-by-tool recovery coverage, and stronger local process isolation/authentication. No code copied or merged.


## 10. Pan-Agent complete registered-tool capability audit (29 November 2026)

### Source snapshot and provenance
- Audited the public GitHub mirror at Euraika-Labs/pan-agent, default branch main, tree/HEAD 14555a81eb1bba3b02a42173ff2a44c077b9500e.
- The README explicitly identifies git.euraika.net/euraika/pan-agent as the source of truth and GitHub as the CI/binary-distribution mirror. The primary GitLab host was not retrievable in this audit, so mirror-to-canonical parity is **not independently verified**. Treat conclusions below as applying to the inspected GitHub mirror snapshot only.
- GitHub main's latest public release is still v0.6.6 (30 Apr 2026). The README describes Phase 13 as in progress, while docs/design/phase13.md labels it PLANNED / design phase with no implementation as of 26 Apr 2026. This documentation/status mismatch and old stable release are release-governance risks.

### Registered tool inventory and approval coverage
The Go registry contains these 24 named tools in the inspected source snapshot:

browser, clarify, code_execution, cron, filesystem, image_gen, interact, keyboard, memory, mouse, ocr, screenshot, session_search, skill_curator, skill_manage, skill_review, skills_list, skill_view, terminal, todo, tts, vision, web_search, window_manager.

Only five names are in internal/gateway/chat.go:gatedTools: terminal, filesystem, code_execution, browser and interact. The desktop dispatcher gates those five and sends every other registered name straight to dispatchTool. The following categories are therefore not protected by that interactive approval round-trip in the main desktop chat dispatcher:
- **Direct desktop control:** keyboard, mouse, window_manager (Windows implementations call user32 APIs for keyboard/mouse injection, window focus/move/resize/close).
- **Screen/privacy access:** screenshot, ocr (capture a display and may forward its content to a configured multimodal provider).
- **Persistent mutation / scheduled execution:** memory (modifies persistent memory/profile files), cron (creates, removes, pauses/resumes/triggers scheduled prompts), skill_manage (skill create/edit/delete and supporting-file writes), and todo (mutates process-local task state).
- **Outbound/network operations:** web_search, vision, image_gen, tts (provider requests; may transmit prompt/text/image-related content depending on configuration).
- **Other registry tools:** clarify, session_search, skills_list, skill_view, skill_curator, skill_review. The latter curator/reviewer tools are described as restricted to their own loops, but they remain registered; enforce exposure boundaries at the host, not just by convention.

The README advertises 22+ built-in tools; the 24-name list above is the inventory found by tracing Go tool registrations in the mirrored source. Tool exposure and actual LLM schema construction should still be checked in a focused runtime proof.

### Classifier details and Windows implications
- approval.Classify has explicit branches only for terminal, code_execution, filesystem and browser. interact is gated but falls through to the default Safe classification, so the UI's risk level/summary does not accurately describe its OS-control capability.
- Browser classification marks operations Dangerous by default, with selected local/file navigation marked Catastrophic. The browser handler separately rejects non-HTTP(S) schemes and private/loopback IP literals unless an environment override is enabled; DNS resolution to private addresses and redirects require further review before relying on it as a complete SSRF boundary.
- Filesystem read/list/search are also classified Dangerous (the code comments note possible exfiltration). Destructive operations are Dangerous by default; the protected-root test checks equality with listed roots, not every descendant path, so it should not be treated as a complete system-path protection policy.
- Windows keyboard/mouse/window manager are direct OS-control tools and are not in the gated set. This is a concrete default-allow gap, not a theoretical future-tool concern.
- code_execution still launches a real interpreter or shell. It creates a temporary directory and enforces a timeout, but does not establish an OS sandbox.
- The bot agent loop still bypasses executeToolCall and directly dispatches tool calls. It must be disabled or placed behind an explicit, narrowly scoped unattended policy before reuse.

### Recovery coverage and product integration
- recovery.Journal.Record supports receipts for filesystem write/delete, shell, browser form and SaaS API actions, and HMAC-redacts payloads before database persistence. recovery.Registry wires filesystem, shell, browser-form and SaaS reversers.
- The inspected tool handlers for keyboard, mouse, window manager, screenshot/OCR, memory, cron and skill management do not themselves demonstrate journal receipt creation. Their lack of an obvious receipt call in these handlers means the recovery UI must not be described as a complete action ledger or universal undo for them.
- Filesystem/shell recovery has explicit limits; browser-form and SaaS actions are audit-only. A journal primitive existing in the repository is not evidence that every tool call is journaled.
- The tool settings list is generated from the registry with every tool marked enabled; the corresponding toggle handler is documented in source as returning 501 Not Implemented. Do not rely on the current UI as a functioning capability-disable boundary.

### Canonical-source and selection consequence
Pan-Agent remains attractive as a small whole-app base, but the inspected mirror is not a safe drop-in foundation for HLNA. The un-gated Windows OS-control tools, un-gated persistent/scheduled mutations, un-gated screen capture, optional/unauthenticated local API trust model, bot auto-dispatch, incomplete recovery coverage and unsigned/old public release all require remediation or replacement. GitLab parity is still unverified. Keep it as a source candidate, not a selection; no code copied or merged.


## 11. Interpreter Workstation package composition and slimming feasibility (29 November 2026)

### What is actually bundled
- Current official Windows release v0.2.270 is 831,623,816 bytes (about 793.1 MiB); Linux DEB is 802,977,568 bytes (about 765.8 MiB), AppImage is 965,846,183 bytes (about 921.1 MiB).
- The repository pins OIX runtime version rust-v0.0.65. Its Windows x86_64 package archive downloaded by scripts/download-oix.mjs is 249.7 MiB compressed in the corresponding OIX GitHub release. The downloader verifies the archive against the published checksum file and extracts the runtime package.
- The package's required runtime structure includes OIX binaries, Codex package metadata, Codex path tools and Codex resources. The installer also bundles pdfcpu, the JS REPL runtime and dependencies, browser-extension relay and dependencies, simple-interface runtime and dependencies, skills/templates/licenses, and other Electron app assets.
- Windows does not bundle the Qwen ASR binary; the current downloader explicitly skips it because Windows voice uses Moonshine. The Qwen model downloader removes any model directory from bundled assets and the model installer downloads model files at runtime on platforms where Qwen ASR is used.
- This corrects the earlier loose description that the installer might be large because of model weights: the Windows package is large even without a bundled Qwen ASR model. The OIX runtime and the set of always-bundled application runtimes are substantial contributors, although the exact per-component byte breakdown of the final installer has not been measured.

### Could HLNA make it smaller?
- A small bootstrap installer that downloads OIX and optional runtimes after installation is technically plausible, but it moves bytes from installer size to first-run downloads/disk usage; it does not make the full runtime lightweight.
- Making Codex-oriented assets or auxiliary runtimes optional may reduce the base package, but must be validated against the Workstation/OIX startup contract, core feature dependencies and release smoke tests. Do not assume these can be deleted safely.
- Replacing OIX with a different runtime would be a real architecture change, not a packaging tweak. It would sacrifice Workstation's integrated runtime unless HLNA separately reimplements the relevant host interfaces and behavior.
- For HLNA, Workstation remains a strong policy/runtime reference but its current all-in-one package conflicts with the lightweight installer goal. A modular installer is a possible future experiment, not yet a demonstrated fix.



## 12. Pan-Agent built-in desktop chat tool-exposure clarification (29 November 2026)

A second pass traced the frontend request, gateway request schema and LLM client. The built-in desktop Chat.tsx sends messages, stream=true and an optional session_id to /v1/chat/completions; it does **not** send a tools array. The gateway's chatRequest accepts an optional Tools array and forwards it to llm.Client.ChatStream, which simply serializes the supplied array into the provider request. Thus the approval/dispatch audit applies to API callers that provide function schemas (and any other caller that supplies them), not proof that the normal desktop chat currently exposes all 24 registered tools to the model.

The /v1/tools endpoint and /tools slash command enumerate the registered tools, but this is a catalog, not evidence that those schemas are included in the chat request. The source comment for the tool toggle handler says it returns 501 Not Implemented; the catalog marks all registered tools enabled. Slash commands such as /tools and /memory are handled locally by the UI; they do not add tool definitions to the LLM request.

This narrows the immediate desktop-chat exposure claim but does not remove the backend design flaw: any API client can submit tool schemas for registered names, and executeToolCall gates only five names. The direct-dispatch bot loop also remains in source; runAgentLoop currently calls ChatStream with nil tool definitions, so reachability depends on provider behavior or another caller/context, but any returned tool_call is dispatched without approval. Treat this as a latent bypass path requiring a single shared policy enforcement point, not as evidence that the standard desktop UI is presently exposing every tool.

**Audit wording correction:** distinguish (1) tools registered/catalogued, (2) tools supplied by a particular client in its Tools array, and (3) tools actually dispatched. Do not conflate the three.


## 13. Goose Desktop whole-application candidate audit (29 November 2026)

### Product and packaging
- Goose is not only an embeddable oi-kit runtime: the repository also contains a complete desktop app and CLI. README describes Goose Desktop as a general-purpose agent for coding, research, writing, automation and data analysis, with MCP extensions and local-model support.
- Latest release observed: v1.61.1 (26 Nov 2026). Windows setup asset is 155.9 MiB; the Windows ZIP is 226.8 MiB. License: Apache-2.0.
- Desktop shell is Electron + React (Electron 45.4.1 in the current package metadata); the agent backend is a separately bundled Rust Goose CLI binary using ACP. This is a materially different shell architecture from HLNA's preferred Tauri + Rust host.
- Goose supports Ollama and local inference, plus a broad provider catalogue and MCP extensions. This provides a substantial amount of existing runtime/UI functionality.
- The built-in Computer Controller extension is disabled by default and its official documentation describes macOS UI automation through Peekaboo. It does not provide equivalent built-in Windows PC control in the inspected release. Windows screen/keyboard/mouse automation would need another extension or a new host adapter.

### Permission model: strong when configured, unsafe default for HLNA
- Goose uses an ordered tool-inspection pipeline (Security, Egress, optional Adversary, Permission and Repetition inspectors) and integrates oi-kit ToolApprovalOperation in the agent state machine.
- In Approve mode, unknown tools require approval by default; explicit user rules can allow, ask or deny. In SmartApprove mode, read-only annotations and LLM-based read-only detection may auto-allow read-only calls; unknown/non-read-only tools require approval. The permission inspector falls back to approval when no permission result is found.
- Critical caveat: GooseMode::default is Auto, and the session database schema defaults new sessions to 'auto'. PermissionInspector explicitly returns Allow for every tool in Auto mode. Thus the mature approval pipeline is bypassed by the stock default unless the user selects Approve or SmartApprove.
- HLNA must not inherit Auto as its default. A hardened fork should default to SmartApprove or Approve, remove/disable Auto for ordinary sessions, enforce policy in the shared runtime, and add tests that every unknown or newly added tool is denied or asks for approval.
- The underlying oi-kit ToolApprovalOperation is optional; hosts that compose their own agent pipeline must deliberately include it and supply their own policy implementation.

### Telemetry and secrets
- Goose's CLI crate default feature set includes telemetry and OpenTelemetry; its portable-default feature set also includes them. The desktop backend has PostHog telemetry code with an explicit opt-in setting; the frontend analytics module currently says frontend event sending is disabled during the ACP migration.
- HLNA's no-telemetry rule requires a custom build with telemetry/OTel features excluded and the telemetry UI/backend paths removed or made inert, rather than relying only on the user's opt-out choice.
- The default Goose CLI feature set includes system-keyring support. The config layer stores secrets in the OS keyring when enabled, with file-based fallback when unavailable/disabled; HLNA should inspect ACLs and fallback behavior before adopting it.

### Assessment
Goose Desktop is now a legitimate additional whole-app candidate, not merely a runtime reference. It is more actively released and has a much more substantial ecosystem than Pan-Agent, with a moderate rather than huge Windows installer. Its main mismatches are Electron instead of Tauri, Auto-mode default approval, no built-in Windows desktop control, and telemetry code/features that must be excluded for HLNA. The oi-kit agent crate remains useful as the lower-level Rust embedding option.

No foundation selected; no code copied or merged.


## 14. Superseding Pan-Agent stock desktop tool-exposure finding (29 November 2026)

This section supersedes any earlier wording that described Pan-Agent as a nearly complete desktop agent with all registered tools available from its normal chat UI.

The stock desktop Chat.tsx sends messages, stream=true and session_id only. It does not send the optional Tools array. The gateway does not populate a default tool schema list; it forwards req.Tools directly to the LLM client. The /v1/tools endpoint only returns name, label, description and enabled status, not JSON schemas. The /tools slash command simply displays that catalog. The toggle handler is 501 Not Implemented.

Therefore the standard desktop chat UI does not currently expose the 24 registered Go tools through the normal function-calling request path. The backend can dispatch tools for API clients that supply their own function schemas, but this is not the same as a working out-of-box desktop agent. This is a substantial product gap for HLNA's intended computer-assistant experience.

**Revised Pan-Agent role:** retain it as a source of Tauri/React shell patterns and Windows-native Go automation tools (keyboard, mouse, window_manager, screenshot/OCR), not as the presumed ready-made HLNA agent foundation. Those tools can be wrapped as a constrained MCP server for a different agent runtime, with a single upstream permission engine controlling calls. This approach would require a small adapter and explicit policy metadata; it avoids inheriting Pan's incomplete chat tool exposure and unauthenticated local API boundary.

This finding, combined with the earlier default-allow and release/provenance issues, removes Pan-Agent from first place as an unmodified whole-app foundation. No code copied or merged.


## 12. Expanded candidate sources (29 November 2026)

The candidate search is reopened; earlier architecture preferences are revisable. See [CANDIDATE_EXPANSION_AUDIT.md](CANDIDATE_EXPANSION_AUDIT.md) for the complete comparison and source links.

### Sentient — personal-assistant engine and architecture
https://github.com/existence-master/sentient
- Candidate reuse: unified agent loop, task state machine/scheduler, typed progress events, tool risk functions, approval policies, subagent limits, local model role routing, memory consolidation, keychain integration, global stop, browser risk policy, notifications and integration adapters.
- License: AGPL-3.0. Alpha. Electron + React + Python/FastAPI + LiteLLM + SQLite/sqlite-vec.
- Critical checks: inspect sandbox backend and terminal/code execution isolation; exact-action approval semantics and all dispatch paths; Windows installer build and signing; low-memory/small-model behavior on target hardware; AGPL compliance.

### Conduit — Tauri/Rust desktop and workflow source
https://github.com/runningpixels/conduit
- Candidate reuse: Tauri shell, Rust provider/keychain boundary, local-only provider enforcement, SQLite persistence, MCP consent/supervision, agent loop, helper agents, workflow graph, scheduling, approval inbox, action diffs and Windows folder confinement.
- License: AGPL-3.0-only; CLA and commercial licensing terms are documented. v1.0.0-rc.40; unsigned installers.
- Critical checks: source-level Windows confinement and process/network boundary; Linux packaging; agent loop completeness; update/signing path; whether full desktop automation is needed or a separate adapter is justified.

### Personal Jarvis / Dodaios — broad product source
https://github.com/Dodaios/Dodaios
- Candidate reuse: agent/routine UX, background missions, specialist delegation, local wiki/memory, voice, computer-use lifecycle, browser integrations and action history.
- License: current repository README reports Apache-2.0; older releases through 1.6.0 retain MIT. Verify exact commit and per-component licensing.
- Critical checks: Windows and Linux builds, policy path, computer-use approvals, Wayland refusal, provider routing, local resource use and dependency footprint.

### Monaw — Windows permission and sandbox source
https://github.com/kailiang0120/monaw
- Candidate reuse: approval tickets, access grants, workspace scoping, Git diff/undo UX, MCP unknown-tool approval and Docker fail-closed mode.
- License: Apache-2.0. Electron + React + Python/FastAPI; Windows-focused.
- Important distinction: advisory host modes provide process cleanup/resource limits, not filesystem/network isolation. Strong isolation requires Docker mode; inspect exact image and mount policy before reuse.

### NOVA — Windows installer/onboarding source
https://github.com/GoatSecurity/nova-ai
- Candidate reuse: Windows bundled-runtime installer, DPAPI credential handling, per-user install and uninstaller data-retention UX.
- License: MIT. README reports 353.72 MB Windows installer.
- Critical checks: small project footprint, release history, CI, security review, real tool sandbox and installer provenance. Not a foundation recommendation yet.

### Goose and Pan-Agent revised roles
- Goose remains an Apache-2.0 runtime/whole-app candidate; compare it directly with Sentient and Conduit. Whole-app Auto mode must be removed/restricted and telemetry compiled out for HLNA.
- Pan-Agent remains MIT and potentially useful for Go/Windows automation and Tauri/React patterns, but not as an assumed complete chat agent. GitLab canonical-source parity remains unverified; its tool/policy gaps are recorded above.


## 13. LaRuche and second-wave sources (29 November 2026)

### LaRuche — high-value Rust/Tauri source, conditional on major policy remediation
https://github.com/infinition/LaRuche
- License MPL-2.0. 17 Rust workspace packages, Tauri desktop, Rust agent engine, SQLite/FTS memory, Ollama/llama.cpp, missions, schedules, watchers, browser extension and native Windows computer control.
- Reuse candidates: agent loop, provider adapters, memory graph, computer-control backend, Windows accessibility tree, visible automation halo/emergency stop, Chrome extension, scheduling/watchers, tool schema validation, secret vault, eval harness and UI patterns.
- Release v1.7.0 assets: Windows 13.2 MiB NSIS / 19.5 MiB MSI; Linux 22.6 MiB DEB / 93.8 MiB AppImage. Latest release 14 Sep 2026; source main has newer activity.
- Critical blockers: MCP/CLI call registry directly and bypass chat approval broker; optional MCP token is off by default; LLM judge can approve sensitive calls; unattended approvals are permissive by default; pattern-class grants are broader than exact-action; shell/Python run on host unless Docker is enabled; Wayland support unverified.
- Do not reuse its approval architecture as-is. Reuse code only behind an HLNA-owned universal capability broker and stricter policy.

### xopc — personal-assistant product UX reference
https://github.com/xopcai/xopc (MIT). Electron/Vite; local-first personal agent, workspaces, tasks, memory, artifacts, tools/MCP and mobile continuation. Computer-use preview is Windows x64/macOS only and needs compatible visual model. Audit local-only defaults, telemetry, data routing and permission path before any code reuse.

### Thoth — feature reference only
https://github.com/zeroitp/Thoth (Apache-2.0). Local Ollama, knowledge graph, 30 core tool modules, workflows, voice, MCP and one-click Windows/macOS installer. 0 stars, forked from row-bot, 203 commits at inspection; policy and isolation not proven.

### SenClaw — Rust agent-daemon architecture reference
https://github.com/SenClaw/senclaw (MIT). Rust daemon, Flutter UI, SQLite, permissions, DAG teams, memory, scheduler, MCP apps and channels. One star, no repo releases; local MLX inference described for Apple Silicon, so Windows target support is unproven.

### Nekko Agent and zanto — focused component references
- https://github.com/nekko-labs/nekko-agent (MIT): local model server, Ollama/LM Studio/vLLM, context inspector, privacy shield, file recovery, scheduled tasks, subagents and MCP; coding/cowork focus, Windows release unsigned, build requires Node and Rust.
- https://github.com/satyamyadav/zanto-rust (MIT): Tauri/Rust local workspace, Ollama, keychain, no telemetry, consented file/shell/web tools and artifact rendering; early release and no broad PC-control/voice/proactivity.


### LaRuche Wayland support correction

The current LaRuche dependency configuration does not enable enigo's optional Wayland/libei features; its lockfile has the X11 backend. XCap 0.9.8 marks Wayland capture as incomplete. Treat the current Linux computer-control implementation as X11-only. Do not promise native CachyOS KDE Wayland support without a new portal/libei backend and actual validation.


## 14. Third-wave reusable sources (29 November 2026)

- **JARVIS (Spidey007-Arch, MIT):** https://github.com/Spidey007-Arch/jarvis — Windows personal assistant with Tauri/Rust shell, Python backend, 99 tools, Ollama, local/online voice, memory, agents, browser/computer control and workflows. Reuse UX, voice, memory, local API supervision and Windows adapters selectively. Do not copy its permissions unchanged: type_text, press_keys, clipboard_set and web_click bypass capability mapping; web_type is only escalated after private data is read. No installer and no Linux support.
- **Operance (MIT):** https://github.com/raunakkathuria/operance — typed-action policy/executor and Linux KDE Wayland adapter. Potentially reuse deterministic host-action contracts, registry/validator, policy, audit/undo and platform-adapter boundary. Fedora-only verified release; CachyOS untested, Windows adapter is scaffold. MCP confirm_pending currently executes pending work without independent human-origin proof; fix before reuse. Narrow action set, ~273.8 MiB RPM.
- **Touri (Apache-2.0):** https://github.com/touri-ai/touri — persistent coding-bot workspaces, approvals, rootless container machines, per-thread MCP tokens, opt-in computer control, human browser takeover, single-use file grants. Reuse isolation/workspace patterns, file grant handling and token scoping; not the core personal assistant.


## 15. Fourth-wave sources (29 November 2026)

- **OpenClaw (MIT):** https://github.com/openclaw/openclaw — mature local gateway, channels, pairing, nodes, typed WebSocket protocol, model/harness plugins and versioned state. Reuse as architecture/channel reference only unless telemetry is disabled and sandbox defaults are hardened. Sandboxing is off by default; update telemetry daily by default; Linux packages ~403–476 MiB.
- **Leon 2.0:** https://github.com/leon-ai/leon — warm/cozy personal assistant philosophy, memory and skills. Follow the unfinished developer preview; desktop app is not released.
- **Proactive Agent:** https://github.com/vcostin/proactive-agent — local Tauri voice, vector memory and proactive scheduling. 4–8 GB model downloads, 16 GB minimum / 32 GB recommended RAM; license not verified, so no source reuse until confirmed.
- **Ambient:** https://github.com/LukeSutor/ambient — Tauri/Rust, llama.cpp, Qwen3VL-2B, SQLCipher, OCR and browser agent. No root license/release observed; last commit Feb 2026. Do not reuse without licensing and maintenance verification.
- **Rust Assistant:** https://github.com/cedricziel/assistant — Ollama, portable Agent Skills, persona/workspace, workers and MCP in Rust; possible orchestration component, not a complete desktop assistant.


## 16. Fifth-wave reusable sources (29 November 2026)

- **Sentient v3 (AGPL-3.0):** https://github.com/existence-master/sentient — reuse/port approval broker, effective-risk model, unprompted-origin policy, untrusted-content outbound reapproval, scoped grants, task approval flow and one-loop architecture. Do not reuse default code backend behavior: auto falls back to an unsandboxed local process when Docker is unavailable. Require genuine OS/container sandbox or disable model-written code. Alpha, unsigned Windows installer, no Linux installer, model requirements exceed target GPU.
- **LaRuche (MPL-2.0):** https://github.com/infinition/LaRuche — reuse Rust assistant runtime, memory, local providers, skills, voice, tasks/watchers and lightweight packaging only behind a replacement security broker. Current LLM judge can approve actions, unknown tools default Safe, unresolved unattended approvals auto-authorize unless strict mode is enabled, and MCP needs human-consent parity proof. Do not copy approval semantics unchanged.
- **Conduit (AGPL-3.0):** https://github.com/runningpixels/conduit — reuse Rust-owned key/network boundary, default-ask MCP consent, exact-action connector consent, scheduled permission sets, taint handling, typed argv execution and Windows restricted-token/Job Object confinement. Artifact sandbox is render-only, not code execution. Whole-app role is workspace, not personal assistant; no native Wayland control. Check AGPL obligations and unsigned installer warning.


## 17. Desktop automation components — new candidates

- **lamco-portal 0.5.4 (MIT OR Apache-2.0):** https://github.com/lamco-admin/lamco-wayland/tree/master/crates/lamco-portal — high-level Rust XDG RemoteDesktop, ScreenCast and Clipboard integration for Wayland through PipeWire; lists KDE Plasma, GNOME and Sway. Strong candidate for HLNA's Linux native-Wayland adapter. Requires xdg-desktop-portal, compositor backend and PipeWire; test on CachyOS before selection. OS portal grant is not per-action HLNA authorization.
- **computer-use-rs 0.3.3:** https://docs.rs/computer-use-rs/latest/computer_use/ — common Rust accessibility/action API for Windows UIA and Linux AT-SPI/X11. On Wayland it documents accessibility trees/actions but no screenshot support; synthetic input only reaches X11/XWayland. Investigate as a Windows/X11 semantic adapter, not the only Wayland backend.
- **Microsoft WinApp CLI (MIT, Public Preview):** https://github.com/microsoft/WinAppCli — Windows UIA patterns and developer verification reference. Not currently proposed as a bundled HLNA runtime dependency.


### lamco-portal configuration caution (29 Nov 2026)
The crate's defaults are broader than HLNA should use: PersistMode::ExplicitlyRevoked, keyboard + pointer, monitor + window, multi-source. Configure least privilege explicitly. Prefer Application persistence for the running app or DoNot for sensitive sessions; use ScreenCast-only for visual-only work, request input devices only for a control session, and keep clipboard opt-in. Session handle drop closes the portal session/streams. Live portal creation test is ignored in CI; validate on actual KDE/PipeWire. Latest source commit 51b84663e7c47dafa9105c0656fb7f8fb4f641ab (26 Nov 2026) also fixed capture work running on a PipeWire real-time thread.


## 18. Cross-platform sandbox candidate

- **Arapuca v0.2.9 (Apache-2.0):** https://github.com/LeGambiArt/arapuca — Rust process sandbox for Linux (Landlock, seccomp, cgroups v2, network/PID namespaces) and Windows (AppContainer, Job Objects, restricted tokens, mitigations), with Rust and C ABI. Candidate for isolating model-written code/build/test processes without Docker prerequisites. New 0.2.x project; Windows end-to-end integration coverage is not yet equivalent to Linux; Linux resource limits require delegated cgroups. Pin and independently audit before reuse. No host-process fallback.
- **Deno runtime:** https://docs.deno.com/runtime/reference/permissions/ — safe JS/TS execution if subprocess and FFI permissions remain denied; not a native shell sandbox.
- **Pyodide:** https://pyodide.org/en/stable/usage/webworker.html — Python/WebAssembly in a worker for narrow computation; no general subprocess/thread/socket support.


## Final preferred candidate pin — 30 November 2026

Row-Bot v5.4.0 is the user-approved foundation direction, subject to proof-of-fit, full dependency/asset licensing and privacy/security gates. Upstream commit: 29f38e47f76e41ba86e866b5d91454f4fd4899c1. HLNA project licence: Apache-2.0. The annotated tag is not marked immutable; the target commit signature is reported verified by GitHub. Keep the exact commit, upstream LICENSE/NOTICE, complete third-party notices and patch/provenance log.

The final reuse boundaries, exact replacements, no-telemetry requirements, Low Power/Balanced/Full profiles and packaging gates are in [FINAL_FOUNDATION_AND_IMPLEMENTATION_BLUEPRINT.md](../planning/FINAL_FOUNDATION_AND_IMPLEMENTATION_BLUEPRINT.md). The Windows payload/licence inventory is in [ROW_BOT_WINDOWS_PAYLOAD_AND_LICENSE_AUDIT.md](../research/foundations/ROW_BOT_WINDOWS_PAYLOAD_AND_LICENSE_AUDIT.md), and the gated import procedure is in [ROW_BOT_SOURCE_ADOPTION_RUNBOOK.md](../research/foundations/ROW_BOT_SOURCE_ADOPTION_RUNBOOK.md). No Row-Bot code has been copied or integrated.


## 8. Row-Bot v5.4.0 — pinned release audit (30 November 2026)

- Canonical upstream: https://github.com/siddsachar/row-bot
- Release: https://github.com/siddsachar/row-bot/releases/tag/v5.4.0
- Pinned commit: `29f38e47f76e41ba86e866b5d91454f4fd4899c1` (commit signature verified by GitHub; tag itself is not marked immutable).
- Exact release LICENSE and NOTICE retrieved from the tag. Row-Bot application: Apache-2.0.
- No application code copied. Remaining checks: complete dependency/asset/model/installer audit; remove install-count reporting; replace CUA Driver due its PostHog telemetry path; perform focused proof-of-fit.
- Pinned Git-tree asset inventory now measured: `static/` 33,026,401 bytes; 20 buddy packs 25,769,247 bytes; 86 WOFF2 font files across 25 families 3,064,784 bytes; 2 WAVs; 18 bundled skills; 27 tool guides; 119 docs MDX files. These are source-tree sizes, not installer sizes. Per-asset licence/provenance remains open.
- The scoped licence scanner and Windows preflight have been updated statically. Neither has been executed on a Windows host; no licence or build gate is cleared by these edits.
- Full findings: [ROW_BOT_V5_4_0_SOURCE_AUDIT.md](ROW_BOT_V5_4_0_SOURCE_AUDIT.md).


## 9. Windows-only execution environment (30 November 2026)

- User currently has a new Windows-only development environment; former CachyOS machine is inaccessible.
- Immediate source/build/proof-of-fit work is Windows-only. Linux remains a required later target, not currently validated.
- Repository preflight: [scripts/windows-preflight.ps1](scripts/windows-preflight.ps1).
- Developer setup: [WINDOWS_DEVELOPMENT_SETUP.md](WINDOWS_DEVELOPMENT_SETUP.md).
- Exact Row-Bot frontend versions: Node v24.15.0 and npm 11.x. Full source installer build additionally needs Python 3.13.2, Visual Studio C++ Build Tools and Inno Setup 6.
- No application source imported yet; current upstream submodule is audit-only.


## 10. Reuse-first foundation re-evaluation — 3 December 2026

A new audit at [REUSE_FIRST_FOUNDATION_AND_SOURCE_ADOPTION_AUDIT_2026-12-03.md](../research/foundations/REUSE_FIRST_FOUNDATION_AND_SOURCE_ADOPTION_AUDIT_2026-12-03.md) supersedes the earlier assumption that the current HLNA-owned implementation should continue expanding before another whole-application comparison.

### Hermes Agent + Desktop — priority whole-app proof-of-fit
- Upstream: https://github.com/NousResearch/hermes-agent
- Inspected immutable release: v0.23.6, commit `a6d60eda2aa6d0bf59189a79647ca8e35600a141`, published 2 December 2026.
- Repository licence: MIT; exact files, assets, skills and transitive dependencies still require individual checks.
- Current desktop: `apps/desktop`, Electron + React; README states it shares the agent, skills, memory and history with CLI/gateway. Windows package contract is MSIX. Desktop source build requires Node >=26.
- Root Python package: Python >=3.11,<3.15; direct core dependencies are exact-pinned and optional integrations are split into extras.
- Scale snapshot: about 268k stars, 61k forks, 1.59 GB repository size and 30,638 tree entries. These are popularity/size signals, not proof of quality or resource efficiency.
- Security finding: `SECURITY.md` explicitly treats OS-level isolation as the only security boundary against an adversarial LLM; in-process approval gates/scanners are heuristics. The default terminal backend runs on the host. Any HLNA adoption must validate whole-process or terminal-backend isolation and default tool exposure.
- Status: strongest maturity/breadth candidate; proof-of-fit only. No source copied or approved.

### Reconfirm other candidates
- Row-Bot v5.4.0 remains a priority candidate at pinned commit `29f38e47f76e41ba86e866b5d91454f4fd4899c1`; Apache-2.0 verified in its source audit. Its Windows installer is about 433.8 MB and its source/dependency footprint remains a key constraint.
- LaRuche v1.7.0's checked LICENSE file is MPL-2.0, while GitHub API licence metadata returned NOASSERTION. Its small public adoption footprint and last observed push on 21 September mean it is not an automatic fallback.
- Sentient v3 is AGPL-3.0 and alpha; Conduit is AGPL-3.0 and release-candidate; Interpreter Workstation's latest observed Windows installer is about 831.5 MB. Keep these as references unless their respective constraints change.

No code adoption is authorized by this register entry. Pin exact files, inspect the full execution/security path and preserve provenance before copying or vendoring.


## 11. Focused subsystem findings — 3 December 2026

### Row-Bot adaptive Learning
- Pinned source: `siddsachar/row-bot@29f38e47f76e41ba86e866b5d91454f4fd4899c1`.
- Strongest donor for correction-driven learning: records selected user work and correction signals, drafts lessons/ways of working/skill changes, tests changes on held-out tasks at equal budget, asks before use by default, supports undo and protects approvals/tools/permissions from learned changes.
- The optional personal-model training path is unsuitable for the user's reported 4 GB VRAM: Row-Bot documents 16 GB NVIDIA VRAM to train and 8 GB to run. Do not adopt this engine.
- Learning's non-training path uses the configured model for drafting/testing, has a default 2M-token monthly cap for model calls, and local model calls still consume compute. Keep HLNA learning opt-in and budgeted.
- Full Row-Bot root dependencies include LangChain/LangGraph, several provider SDKs, NetworkX, NumPy, APScheduler and other broad dependencies. Learning modules are tightly integrated with Row-Bot contracts; perform module-closure work before considering direct reuse.

### Hermes skill lifecycle and memory
- Pinned source: `NousResearch/hermes-agent@a6d60eda2aa6d0bf59189a79647ca8e35600a141`.
- Skills follow the Agent Skills-compatible `SKILL.md` format with optional references/templates/assets/scripts and progressive disclosure (metadata first, full content only when loaded).
- Curator tracks agent-created skill use and can stale/archive unused skills recoverably; optional idle-time model review can propose consolidations/patches. Good low-overhead lifecycle design.
- Built-in memory uses bounded, human-readable `MEMORY.md` and `USER.md` snapshots; good lightweight baseline.
- Direct modules remain coupled to Hermes profile/config/tool/CLI APIs. Reuse format and lifecycle patterns first.

### First direct-code donor candidate
- Row-Bot `src/row_bot/capability_search.py` at the pinned commit is a provider-neutral, standard-library-only lexical search module used by tool and skill discovery. Upstream tests cover exact/prefix/substring match tiers, aliases, deterministic ties, stemming, bounded results and false positives.
- Apache-2.0 applies at the repository level; if vendored, include a copy of the license, retain attribution/provenance and record any modifications. No code has been copied yet.
- The larger Row-Bot discovery adapters depend on LangChain/Pydantic and Row-Bot agent-budget/profile contracts; do not import them wholesale.

See [the detailed focused source audit](../research/foundations/REUSE_FIRST_FOUNDATION_AND_SOURCE_ADOPTION_AUDIT_2026-12-03.md#11-focused-source-inspection--adaptive-learning-skills-tools-and-memory).



## 14. HLNA-owned interface — explicit decision

- User decision: HLNA's interface is a first-party product differentiator and will be designed and implemented by us.
- Do not adopt assistant-ui, Hermes Desktop's renderer, or another assistant-specific UI framework as the primary interface.
- The pinned assistant-ui inspection remains a research reference for interaction/accessibility patterns only; no package import is approved.
- HLNA owns chat, streaming presentation, navigation, overlay, agent/task activity, approvals, skills, memory, learning, automation, model/resource controls, permissions, visual identity and motion.
- Keep Tauri and the existing host/backend/SQLite authority. Build HLNA-owned TypeScript surfaces on existing IPC; the current renderer is imperative TypeScript, and a framework migration is not pre-approved.
- Continue reuse-first research for non-UI infrastructure. Generic low-level visual primitives may be considered only through separate proof-of-fit and must not dictate HLNA's product structure.
- UI controls never enforce security; consequential actions remain host/broker-authorized and backend-state-driven.

Detailed rationale and acceptance criteria: [HLNA-owned interface decision](../research/foundations/REUSE_FIRST_FOUNDATION_AND_SOURCE_ADOPTION_AUDIT_2026-12-03.md#14-hlna-owned-interface--explicit-product-boundary).


## 15. Agent execution, adaptive learning and memory — current disposition

- Hermes agent loop: **reference only**; internal context, registry, session and provider contracts make it unsuitable as a small drop-in runtime.
- Row-Bot LangGraph runtime: **defer**; keep the working HLNA loop until a measured proof-of-fit supports migration.
- Row-Bot turn budgets and no-progress protections: **adapt selectively**; prioritize bounded iterations, deterministic loop detection, cancellation and exactly-once finalization concepts.
- Row-Bot durable parent/child orchestration: **defer**; it is a substantial checkpoint/task-store subsystem and not part of HLNA's default single-agent profile.
- Row-Bot Controlled Self-Evolution: **adapt the proposal lifecycle**, not the engine; user-reviewed proposals, preview/diff, explicit approval, audit trail, rollback and rejection memory.
- Row-Bot graph memory and Dream Cycle: **defer optional**; begin with SQLite and bounded lexical retrieval, then evaluate lazy vector/graph retrieval and idle-aware refinement only after resource measurement.

Detailed pinned-source findings: [Agent execution and adaptation comparison](../research/foundations/REUSE_FIRST_FOUNDATION_AND_SOURCE_ADOPTION_AUDIT_2026-12-03.md#16-pinned-source-comparison--agent-execution-budgets-and-user-approved-adaptation).


## 16. Skill package and parser proof-of-fit

- **Adopt:** the ecosystem-compatible `SKILL.md` package convention and metadata-first/progressive-disclosure lifecycle.
- **Do not import:** Row-Bot's complete `src/row_bot/skills.py`; it is coupled to Row-Bot config, registry, paths, provenance and application lifecycle.
- **Do not add PyYAML yet:** Row-Bot's parser uses `yaml.safe_load`, while HLNA's embedded Python sidecar deliberately runs isolated with `-I -S -B` and a restricted standard-library runtime. Adding ambient site-packages would weaken the boundary.
- **Next proof-of-fit:** compare a host-side Rust YAML parser with a strictly limited frontmatter format. Do not create a general-purpose home-grown YAML parser.
- **Security contract:** skill instructions are untrusted guidance; manifest tool names never grant capabilities. Host/broker policy alone authorizes tools. References/assets must be path-confined; scripts remain disabled until OS-level isolation and explicit approvals exist.
- Preserve the existing Calculation skill and current allowlist while defining the file-backed library contract.

Detailed assessment: [Row-Bot skill parser proof-of-fit](../research/foundations/REUSE_FIRST_FOUNDATION_AND_SOURCE_ADOPTION_AUDIT_2026-12-03.md#17-skill-engine-implementation-proof-of-fit--row-bot-parser-versus-hlna-runtime).


## 17. Controlled evolution implementation evidence

- Row-Bot's pinned subsystem tests confirm proposal persistence/status transitions, duplicate suppression after terminal actions, filtering of invalid skill proposals, and that a proposed skill is absent until an explicitly approved apply action.
- Reuse the **proposal lifecycle pattern**, not Row-Bot's engine or its insight/thread/skills dependencies.
- HLNA's acceptance boundary: generating a proposal never mutates durable state; only a validated, directly user-approved action may change memory/settings/skills, with preview, provenance, audit record, verification and rollback where supported.
- Skill-writing proposals remain deferred until file-backed packages and their trust/tool-authority boundary exist.

Evidence and detailed HLNA flow: [Controlled evolution proof-of-fit](../research/foundations/REUSE_FIRST_FOUNDATION_AND_SOURCE_ADOPTION_AUDIT_2026-12-03.md#18-controlled-evolution--implementation-and-test-proof-of-fit).


## 18. Standards and local retrieval baseline

- Target the Agent Skills `SKILL.md` directory/frontmatter/body convention and progressive disclosure: https://agentskills.io/specification
- Treat optional `allowed-tools` metadata as descriptive/untrusted only; HLNA's host/broker remains the sole capability authority.
- Evaluate SQLite FTS5 as the first local memory-search candidate before embeddings or a separate vector store. Feature-detect the bundled SQLite build, benchmark it and preserve lexical fallback.
- Index approved memory records and metadata only; do not automatically ingest all raw conversations.


## 19. SQLite memory implementation fit

- The current Python `SQLiteConversationStore` is a durable conversation-history store, not yet a user-memory system. It stores conversations/messages only and explicitly excludes credentials, raw tool arguments, attachments and generated execution instructions.
- Keep it as the canonical SQLite authority; do not create a second database for memory.
- FTS5 is the preferred first retrieval experiment because it can be accessed through the existing standard-library `sqlite3` connection without a new Python package, but production adoption is gated on an actual virtual-table probe in the packaged embedded CPython runtime.
- Proposed future design: typed/provenance-bearing `memory_records` plus a derived FTS index, with transactional update/delete/expiry consistency and a deterministic lexical fallback.
- Do not index raw conversations by default; index only approved/searchable memory projections. No schema change is approved yet.

Detailed current-source mapping and migration gates: [SQLite memory proof-of-fit](../research/foundations/REUSE_FIRST_FOUNDATION_AND_SOURCE_ADOPTION_AUDIT_2026-12-03.md#20-hlna-sqlite-memory-proof-of-fit--current-implementation-versus-planned-design).

## 20. Row-Bot capability-search adoption tracking

- Separate draft PR #10 proposes a narrow vendoring of `src/row_bot/capability_search.py` at immutable commit `29f38e47f76e41ba86e866b5d91454f4fd4899c1`, with the Apache-2.0 license retained and attribution header.
- Its scope is provider-neutral standard-library lexical discovery for the existing built-in skill metadata, plus bounded `skills.search` IPC and UI search.
- This is not a foundation selection and does not import the Row-Bot agent runtime, LangGraph, memory, learning engine, or skill installer. It remains a separate unmerged PR and should be reviewed/tested independently.


## 21. Rust skill parser candidate comparison

- **Leading prototype candidate:** `aussierobots/turul-agent-skills` v0.1.4 at `104bc8d5c5d1540a221e010b4c77e7609311d41a`. Dual MIT/Apache; Rust-only parser closure (`unicode-normalization`, `unicode-properties`, `saphyr-parser`, `thiserror`); no async runtime/network/LLM dependency.
- It has bounded discovery (depth 6 / 2,000 directories), rejects YAML aliases/tags/flow collections and nesting above 64, and checks directory symlink containment.
- **Not approved as-is:** no per-file byte cap; `SKILL.md` file reads follow symlinks; full bundled-file enumeration is uncapped; project is very new and MSRV is Rust 1.94.
- Require an HLNA wrapper for byte/count limits, canonical path/symlink checks (including `SKILL.md`), and strict host-owned authorization. Scripts remain disabled.
- Govcraft `agent-skills` is not a better drop-in because its pinned manifest depends on `serde_yml 0.0.12`; Cersei similarly depends on deprecated `serde_yaml 0.9` and Cersei contracts.
- Keep `serde-saphyr` as a general parser alternative, but it still requires HLNA-specific schema, path and lifecycle code.

Detailed pinned source review: [Rust Agent Skills parser candidate](../research/foundations/REUSE_FIRST_FOUNDATION_AND_SOURCE_ADOPTION_AUDIT_2026-12-03.md#21-rust-agent-skills-parser-candidate--pinned-source-review).


## 22. Tauri host integration boundary

- If the Rust skill parser prototype is adopted, place it at the trusted Tauri host boundary, not inside the isolated Python sidecar. The sidecar remains launched with `-I -S -B`.
- Prefer a small host-side domain crate/module that accepts only host-configured roots, applies file/count/path limits, returns typed metadata/diagnostics, and loads activation content only by canonical package ID.
- The WebView must not provide arbitrary filesystem paths. The parser cannot grant tools; `allowed-tools` remains inert and the host/broker allowlist remains authoritative.
- Activation content must be bounded before crossing the existing 1 MiB JSONL IPC frame limit. Scripts remain disabled.
- This is a proposed boundary only; no IPC or runtime code has changed.

Detailed mapping: [Tauri host parser integration boundary](../research/foundations/REUSE_FIRST_FOUNDATION_AND_SOURCE_ADOPTION_AUDIT_2026-12-03.md#22-skill-parser-integration-boundary-in-the-current-tauripython-architecture).


## 23. Tool ecosystem source comparison

- HLNA currently has one brokered calculator capability, one built-in Calculation skill, and no general tool registry, MCP runtime, plugin runtime or external tool marketplace.
- Row-Bot's central registry/catalog offers useful patterns: persisted enablement, fail-closed unreadable configuration, passive metadata snapshots, unified source-aware catalog rows, revisions/pagination/truncation and separation of catalog display from handlers. Its registry is application-coupled and is not a drop-in.
- Hermes offers useful patterns: declarative tool registration, explicit discovery tests, availability caching, deferred tool schemas and bounded BM25 metadata search. Its registry/executor is deeply coupled to Hermes runtime; the catalog uses `snowballstemmer`.
- Adopt patterns only: separate registry/catalog/policy/dispatcher; passive bounded search; schema-on-demand; visible source/provenance/enablement; sequential execution by default. Every call still goes through HLNA's broker immediately before dispatch.
- Do not import either full registry/executor or add MCP/plugin runtimes until isolation and permission mediation have passed separate proof-of-fit.

Detailed source-level comparison: [Tool ecosystem proof-of-fit](../research/foundations/REUSE_FIRST_FOUNDATION_AND_SOURCE_ADOPTION_AUDIT_2026-12-03.md#23-tool-ecosystem-proof-of-fit--registry-catalog-discovery-and-execution).


## 24. MCP protocol SDK candidate

- Preferred future protocol implementation: official Rust SDK `modelcontextprotocol/rust-sdk`, crate `rmcp`, inspected at `eae4a0f275ac4ec5feaca2f06604c96d2808ff61` (3 Dec 2026), workspace MSRV 1.88.
- Feature-gated transports allow a client-only/minimal build; disable default features and select only the needed transport/auth options if adopted.
- Licensing is transitioning: new code Apache-2.0 while some non-relicensed contributions remain MIT. Verify exact crate and dependency license closure before shipping.
- **Not adopted now:** no concrete HLNA MCP integration need; local stdio servers require OS-level isolation and remote servers require explicit trust/credential controls.
- When needed, use the official SDK rather than implementing MCP protocol/transport ourselves, but route every tool call through HLNA's registry and capability broker. MCP annotations never grant authorization.

Detailed assessment: [Official MCP Rust SDK](../research/foundations/REUSE_FIRST_FOUNDATION_AND_SOURCE_ADOPTION_AUDIT_2026-12-03.md#24-mcp-protocol-integration-candidate--official-rust-sdk).


## 25. HLNA-owned extensible capability architecture

- Added proposed architecture contract: `docs/architecture/EXTENSIBLE_CAPABILITY_ECOSYSTEM.md`.
- It separates immutable registry definitions, passive catalog/search, existing broker policy, and host dispatcher.
- Defines package metadata, install/review/enable/configure/invoke/update/remove lifecycle, schema-on-demand, bounded resource budgets and staged MCP adoption.
- HLNA owns its complete UI and visual language. No external UI is selected or transplanted; donor research is limited to backend patterns and protocol implementations.
- Status is design-only. No registry, manifest parser, package installer, MCP runtime, new dependency or UI code has been implemented.



## 26. Phase A source mapping

- Added `docs/architecture/CAPABILITY_ECOSYSTEM_SOURCE_MAPPING_AND_PHASE_A_PLAN.md`.
- Maps the proposed registry/catalog/dispatcher to existing HLNA source files and preserves the current broker, exact policy engine, audit sink, calculator, chat loop, built-in skill catalog, Tauri surface gate and sidecar bridge.
- Phase A is deliberately limited to registering the existing calculator and adding passive list/describe APIs; no new tool, MCP, package installer, dynamic imports, memory schema or UI redesign.
- The dispatcher must enforce argument/result byte/depth limits not currently provided by `ActionRequest`; trusted host context alone supplies risk and interactive state.
- **Not yet authorized for implementation:** the foundation choice and rollback point must be resolved first.


## 27. Revised whole-foundation recommendation

- Compared pinned Row-Bot `pyproject.toml` and lock closure with Hermes core/extra dependency policy and desktop package.
- Row-Bot has a broad mandatory root dependency set (provider clients, LangChain/LangGraph, web server, search, scheduler, UI/system integrations and document/media support); heavier features are partly extras, but the full all-extras closure is substantial.
- Hermes has a more selective exact-pinned core and optional/managed feature environments, but its Electron desktop is a large separate application requiring Node >=26 and conflicts with HLNA's first-party Tauri/overlay UI ownership.
- **Recommended:** retain HLNA's working Tauri + Rust host + Python sidecar + React/TS UI and broker; selectively adopt Hermes patterns/components first, Row-Bot components second, and standalone protocol/parser libraries when justified.
- Do not import either complete application, desktop shell, full agent executor or plugin runtime. Reconsider only after a pinned Windows/Ollama/resource/license/security proof-of-fit.
- Existing Windows build remains rollback baseline; no application source replacement has occurred.


## 28. Skill, memory and adaptive-learning donor shortlist

- Hermes `skills_tool.py`: primary pattern donor for progressive skill listing/viewing, profile-scoped roots and bounded discovery cache; not a drop-in due runtime/config/plugin coupling.
- Row-Bot `skills.py` and skill hub: secondary donor for SKILL.md parsing, source provenance, bundled/user precedence, enable/pin/on-demand states and review-before-install lifecycle.
- Hermes `memory_manager.py`: reference for provider contracts, egress redaction, bounded prefetch and stuck-provider containment; defer external providers.
- Row-Bot `memory.py` / `memory_evolution.py`: donor concepts for evidence, provenance, confidence, tiers, lifecycle/review and bounded evolution journal; graph/vector pipeline not adopted.
- HLNA direction: local structured approved preferences and episodic workflows first; FTS5 before embeddings; reviewable adaptation without mandatory model-weight training.
- Full source assessment in audit section 28.


## 29. Agent loop and tool-registry donor findings

- Hermes `agent/conversation_loop.py`: mature retry/tool-round/context/finalization lifecycle, but deeply coupled to Hermes sessions, prompt, provider, compaction and plugin systems. Reuse isolated algorithms only; do not transplant loop.
- Hermes `tools/registry.py`: useful ToolEntry metadata (schema, handler, availability, timeout, result cap), centralized discovery and bounded errors. Avoid import-time registration; HLNA should explicitly register reviewed built-ins.
- Row-Bot `src/row_bot/tools/registry.py`: useful fail-closed unreadable config, atomic revision-checked persistence and passive catalog snapshots; host-specific coupling prevents drop-in reuse.
- Row-Bot `agent_orchestrator.py`: durable SQLite lifecycle/events/steering/recovery patterns; defer multi-agent orchestration until single-agent sequential execution is robust.
- Detailed source assessment in research audit section 29.
