# HLNA — Execution Roadmap and Exit Criteria

**Repository:** `joedanielmsn/Assistant_v2` is the single complete HLNA repository. Every plan, source component, integration, build, installer, test, release and future update stays here.

## Stage 0 — Product baseline and repository consolidation
**Status: COMPLETE.** The master plan, architecture, source reuse register, security requirements, platform plan and research are consolidated in one repository. Windows is the current platform; CachyOS/Linux remains a required future target.

## Stage 1 — Foundation direction and static source review
**Status: USER-APPROVED DIRECTION; STATIC REVIEW COMPLETE.** Row-Bot v5.4.0 at `29f38e47f76e41ba86e866b5d91454f4fd4899c1` is the approved foundation direction, subject to proof-of-fit, licensing and privacy/security gates. LaRuche v1.7.0 is fallback. The exact Row-Bot source remains pinned as an audit-only submodule; no application source has been imported.

Completed: whole-app comparison, source/startup/resource static reviews, release LICENSE/NOTICE check, initial telemetry/CUA findings, Windows packaging workflow and payload-manifest inspection.

Open: complete Python/native/frontend/assets/models licensing; prove Windows baseline; remove install-count telemetry; replace CUA Driver; prove permission-broker enforcement; measure real runtime behavior.

## Stage 2 — Windows proof of fit and compliance gates
**Status: ACTIVE; Windows development prerequisite preflight and first lockfile-only licence inventory PASSED on 30 November 2026. Licence reconciliation, source-build, runtime and performance gates remain open.**

Work:
- Complete exact Windows installer/payload and WebView2 investigation. The development preflight has passed on the user's Windows host: Git 2.56.1, Node 24.15.0, npm 11.12.1, Python 3.13.2, uv 0.13.8 and WebView2 157.0.4341.60. Installer-mode checks (MSVC, Inno Setup 6 and Tcl/Tk) have not been run.
- A recursive pinned Git-tree inventory is recorded: static assets 33.0 MB; buddy packs 25.8 MB; fonts 86 WOFF2 files / 25 families / 3.06 MB; sounds, skills, tool guides and docs content are separately counted. Generate the actual staged-payload SHA-256 manifest next.
- A first lockfile-only scanner run generated 2,596 records across seven scopes: desktop frontend 414, docs site 1,289, optional learning engine 152, WhatsApp bridge 117, install-count service 159, Railway relay 159, upstream desktop runtime 306. Statuses: 2,062 declared licences needing verification, 73 human review, 458 not reconciled to an installed environment, 3 unknown. This is preliminary metadata inventory, not licence clearance; no installed environment or actual licence files were inspected. Next reconcile the selected minimal Python environment and inspect package files/native libraries/fonts/icons/sounds/skills/docs/models.
- Select a minimal core runtime profile rather than shipping all extras by default.
- Prepare privacy/security patches and the HLNA-owned Windows automation adapter.
- Run one compact Windows source build/launch/chat/persistence/approval smoke with local Ollama and outbound-network observation.
- Capture idle/startup/active resource baseline.

Exit: mandatory license and security gates have evidence; app runs on Windows with the required core workflow; no product telemetry; permissions fail closed; runtime/resource measurements recorded.

### Executed Windows prerequisite evidence — 30 November 2026

The user cloned `integration/row-bot-v5.4.0` to `C:\Users\Daniel\Projects\Assistant_v2`, verified the repository head `b282914daa7ef10fc9c1d4b17d62a23627bdaeeb`, and confirmed the audit-only Row-Bot submodule at `29f38e47f76e41ba86e866b5d91454f4fd4899c1`. The updated `scripts/windows-preflight.ps1` then completed with **“Preflight passed for the requested scope.”**

Python 3.13.2 was selected by temporarily prepending its install directory to the current PowerShell PATH because Python 3.15.2 is also installed and otherwise takes precedence. No permanent PATH change was made. PowerShell blocks the `npm.ps1` wrapper under the current execution policy; npm 11.12.1 is installed and the preflight detects it successfully. Use `npm.cmd` rather than weakening the execution policy.

This is prerequisite evidence only. No app dependencies, frontend build, application build, installer build, runtime launch, outbound-network observation or resource benchmark has been executed. The lockfile-only dependency licence scanner has since executed successfully; installed-environment reconciliation remains unexecuted.

## Stage 3 — Controlled source adoption
**Status: BLOCKED ON STAGE 2 EXIT.**

Import the reviewed immutable upstream commit as a Git subtree under one canonical path. Preserve upstream history where practical, retain exact LICENSE/NOTICE and third-party notices, generate provenance and SBOM, and record every modified/removed/replaced upstream path. See [ROW_BOT_SOURCE_ADOPTION_RUNBOOK.md](../research/foundations/ROW_BOT_SOURCE_ADOPTION_RUNBOOK.md).

## Stage 4 — HLNA identity, lifecycle and data ownership
Apply product identity, user data paths, local-first defaults, provider abstraction, lifecycle supervision, recovery and update strategy. Exit: reproducible HLNA Windows development build.

## Stage 5 — Security and capability broker
Implement the default-deny broker, exact-action grants, permission center, activity journal, tool provenance, authenticated IPC, secret handling and fail-closed behavior. Ensure chat, MCP, plugins, agents, tasks, schedules and desktop actions cannot bypass policy.

## Stage 6 — Core assistant experience
Integrate local chat, Ollama-first model setup, optional OpenAI-compatible/local backends, persistence, memory controls, skills, tasks/missions, bounded delegation and recovery.

**Current implementation evidence (3 December 2026):** Windows local chat and restart persistence have user confirmation. The Ollama adapter supports a bounded host-owned tool loop with only a brokered calculator; the desktop exposes an opt-in first-party Calculation skill. PR #6 merged into `integration/row-bot-v5.4.0` as `62bf4aa`, with both Python/Rust and Tauri CI workflows passing. This is a working core slice, not completion of memory, tasks, missions, delegation or optional provider work.

## Stage 7 — Browser, tools and computer use
Add optional browser automation and HLNA-owned Windows UI Automation/consented Windows Graphics Capture adapters behind the common permission broker. Screen awareness remains off by default and separate from control.

## Stage 8 — Optional voice, learning and screen context
Keep voice, model downloads, local embeddings, learning/training and screen context modular, lazy-loaded, visible and user-controlled. No surprise background downloads or training.

## Stage 9 — CachyOS/Linux and native Wayland
Deferred until Linux access returns. Implement and validate KDE Wayland portals/PipeWire, Linux packaging and the supported capability set on real CachyOS.

## Stage 10 — Installers and release hardening
Produce Windows and CachyOS installers for fresh OS installs; verify runtime prerequisites, offline/recovery behavior, upgrade/uninstall/data retention, signing, notices and SBOM.

## Stage 11 — Refinement and maintenance
Optimize startup, idle CPU/RAM, responsiveness, inference throughput and gaming impact. Review upstream updates and replace components when evidence shows a substantial improvement.

## User-effort constraints
- Assistant should do most research, planning and implementation.
- Use VS Code and a guided workflow.
- Prefer free development tools/services.
- Minimize progress pings; report at meaningful milestones or decisions.
- Consolidate necessary terminal actions into a small number of batches.
- Avoid broad test cycles; run essential targeted checks and accurately label what was executed.
- Installer size is secondary to runtime performance.


## Stage 2 addendum — exact pinned telemetry boundaries (30 November 2026)

The pinned Row-Bot source confirms two concrete desktop telemetry paths that HLNA must remove rather than merely disable:
- First-party install counting in `src/row_bot/install_count.py`, including the collector URL, default-enabled scheduler, persisted install ID/deletion secret, UI/API/contracts/tests and separate Cloudflare Worker.
- CUA Driver 0.20.0 in `computer_use/readiness.py` and `cua_runtime_manifest.json`, including a third-party PostHog endpoint and disclosure gate.

Keep computer-use as a capability, but replace CUA Driver with HLNA-owned Windows/Linux adapters behind the common broker. Preserve the explicit ONNX Runtime telemetry-off hook and inspect optional learning-engine reporting controls. The removal gate now requires source-level call-path review, a built-payload string/dependency scan, no install-count state file, and outbound-network observation during the Windows smoke test.


### Executed preliminary licence inventory — 30 November 2026

The user pulled `d65509c9136b587c1f3a9946e1d5aec3fa6b6e26` and ran `py -3.13 .\scripts\audit_dependency_licenses.py --root . --out .\artifacts\licence-audit` from the repository root. It wrote JSON and Markdown reports locally. Counts and scope breakdown are recorded in `docs/research/foundations/ROW_BOT_WINDOWS_PAYLOAD_AND_LICENSE_AUDIT.md` and `docs/planning/NEXT_SESSION_PLAN.md`. The report is not committed; it was a lockfile-only metadata pass, with no installed Python environment, package-file inspection, or compatibility verdict.


### Stage 2 addendum — runtime profile and source-reuse boundary (30 November 2026)

Static inspection now confirms the standard upstream Windows installer exports and installs **all** optional Python extras. Do not use that profile as HLNA's default. The upstream payload manifest also copies the entire `static/` directory, including the 20 Buddy packs, 86 WOFF2 files across 25 font families and bundled vendor scripts. Font/Buddy provenance and Mermaid's exact licence remain unresolved; a reviewed per-file asset allowlist is required.

The source architecture is more coupled than a simple core/optional split suggests: the startup warm-up imports knowledge graph, MCP runtime and tools; the tool package registers 38 modules; the agent module directly depends on LangChain/LangGraph, provider routing, persistence and tool registration. The small FastAPI server shell is reusable, but the full `app.py`/agent path is not a minimal core transplant.

**Updated proof-of-fit direction:** retain Row-Bot as a candidate source of proven subsystems and packaging patterns, but establish a thin HLNA-owned host/provider contract and prove Ollama chat, persistence, cancellation and a read-only tool first. Narrow startup imports and tool registration; add optional capabilities as separately locked packs. No source adoption until asset, dependency, privacy and permission gates pass.

Latest repository audit commit: `b5864e893eb5715d55e247cafc2a3a98493ed667` (planning update follows the detailed audit commit). Main branch synchronization is pending this commit.


### Stage 2 addendum — refined dependency boundary (30 November 2026)

The pinned startup graph has now been traced more precisely. The voice coordinator itself is standard-library-only; the heavyweight voice model packages are optional. Startup still imports the knowledge graph (NetworkX/NumPy), MCP runtime wrapper (LangChain Core/Pydantic; MCP SDK lazy), and the 38-module tool registry. The upstream tool "core" group includes broad actions and integrations that are not appropriate for HLNA's minimal default. The base dependency set and verifier also include hosted-provider and search SDKs even for local Ollama use.

The first-slice recommendation is now a thin HLNA-owned host with local Ollama-compatible streaming, cancellation, SQLite history, a default-deny permission broker and a very small set of explicitly brokered read-only tools. Reuse Row-Bot modules selectively; keep the full LangGraph/agent runtime as a possible optional advanced capability pending evidence. The exact minimal lock and import graph still need to be proven in a clean environment.

Detailed evidence: `docs/research/foundations/ROW_BOT_WINDOWS_PAYLOAD_AND_LICENSE_AUDIT.md`, section 14. Planning commit: `6a90d935cb8e952aa8a4cdf105f836b9e0242b1b`.


### Stage 2 addendum — capability map and asset acquisition provenance (30 November 2026)

Audit section 15 now maps the pinned tool modules to HLNA capabilities and identifies calculator/system information as early read-only candidates after broker adaptation. Filesystem requires scoped grants; shell/process execution and broad integrations are not part of the default first slice. Browser/computer use, channels, MCP, voice runtimes, media/design, graph memory and advanced agents remain optional/deferred until their dependencies, licences and permission boundaries are proven.

The font acquisition script confirms Google Fonts CSS2 was used without retaining immutable source URLs or per-family notices; the font resolver also has a Google Fonts CDN fallback. HLNA should use a small documented local/system font set and avoid remote font fallback by default. Voice NOTICE evidence includes model-specific terms (including NVIDIA Open Model License for optional Nemotron weights), so model assets need their own manifest and terms review. Reveal.js 5.1.0 is version-pinned in the download script; retain its MIT notice and hash. Mermaid remains unresolved and excluded.

Detailed evidence: audit sections 15 and the asset provenance follow-up in `ROW_BOT_WINDOWS_PAYLOAD_AND_LICENSE_AUDIT.md`. Latest planning record: `e158e93c81168d04a96bae84f89402844c19894d`.


### Stage 2 addendum — skills, guides and sound payload (30 November 2026)

The pinned source includes 18 bundled skills, 27 tool-guide directories and two WAV sound effects. Sampled skills identify Row-Bot as author but contain Row-Bot-specific tool and memory instructions; adapt only the workflows HLNA supports and preserve provenance. Include only matching tool guides. The WAV files have no established creator/licence evidence and should be excluded or replaced with original HLNA assets. This joins the existing decision not to wholesale-copy fonts, Buddy packs or unresolved Mermaid assets.

Detailed evidence: section 16 of `ROW_BOT_WINDOWS_PAYLOAD_AND_LICENSE_AUDIT.md`. Latest plan record: `3609c86bada367298d8362509c13e154d79a0d2e`.


### Stage 2 addendum — React frontend reuse boundary (30 November 2026)

The upstream React frontend is not a standalone chat client: its entry point wires Buddy, knowledge, proactive, access/native, PWA and broad workspace systems. Its API controller (~230 KB), HTTP transport (~100 KB) and wire types (~70 KB) depend on the generated Row-Bot client-platform contract. Reuse isolated UI primitives, accessibility patterns and responsive layout components; do not transplant the complete shell/controller unless HLNA also adopts the corresponding broad backend protocol. The first HLNA UI should target a small HLNA-owned chat/permission API.

See audit section 17. Latest planning commit: `04bbc940bf05049b8ac1433e19c88f2ce6be126c`.


### Stage 2 addendum — import boundaries and payload governance (30 November 2026)

A capability-by-capability import-boundary matrix is now recorded in section 18 of the Windows payload/licence audit. It confirms the implementation direction: an HLNA-owned composition root, compact Ollama-compatible streaming adapter, SQLite conversation store, default-deny broker and tiny tool allowlist; optional advanced agents, LangGraph, graph/vector memory, MCP, voice, tasks, browser/computer use, messaging and media remain deferred until separately justified and brokered. The matrix distinguishes static observations from unverified extraction boundaries.

The next evidence step is a reproducible import graph and isolated clean-environment probes for the nine named upstream roots. In parallel, implement a deterministic staged-payload SHA-256/provenance manifest with a reviewed allowlist and release blocking for unmapped or review-state files. No upstream application source has been imported and no runtime proof is claimed.


## Stage 4 addendum — dual desktop surfaces and Helena overlay (3 December 2026)

**User-approved product direction:** HLNA Desktop and Helena Overlay are two separate, independently managed desktop experiences backed by one shared HLNA Core. They are not two modes inside one window.

- **HLNA Desktop:** the full workspace for chat, conversations, memory, skills, missions/activity, model/provider management, settings and permissions.
- **Helena Overlay:** a compact, movable, resizable, always-on-top desktop companion that can remain available over other applications. It has its own window lifecycle and can be launched, hidden, paused or closed independently of HLNA Desktop.
- **Shared core:** both surfaces use the same model/provider sessions, conversation state, memory, tools, settings and permission broker. Avoid duplicate model instances, duplicated data stores or separate agent loops. The trusted Rust host remains the owner of shared backend and sidecar lifecycle.
- **Lifecycle:** closing/minimizing HLNA Desktop must not implicitly close the overlay. The overlay must not require the full chat window to remain visible. App-wide exit is a distinct explicit action that shuts down both surfaces and the shared core cleanly.
- **Interaction:** the overlay is compact by default, draggable, resizable, position-persistent and supports a small interaction surface. Helena can animate naturally while idle and use speech-synchronised gestures/expressions while responding. Animation intensity and motion must be configurable.
- **Visual direction:** retain the user-approved semi-transparent liquid-glass treatment, dark cosmic background and ARK-inspired metallic neon palette (cyan/teal as the dominant accent, with restrained violet/electric-blue/amber). Helena should use the user's intended canonical “The One Who Waits” holographic appearance, not a generic human fantasy interpretation.
- **Safety and privacy controls:** microphone/listening state must be unmistakable; listening is off by default. Provide immediate mute/pause, hide, click-through/pass-through and stop controls. Voice, screen awareness and background capture remain separately permissioned and off unless enabled. Overlay animations must respect reduced-motion settings; transparency must have a readable high-contrast fallback.
- **Window behavior:** use separate Tauri windows (or an equivalently isolated surface) with separate visibility, focus, z-order, size and position state. Both surfaces expose only narrow, typed commands to the same trusted Rust host. Window identity is validated in the host; the overlay receives no broader permissions merely because it is always present.
- **Packaging:** initially ship as one HLNA installation with two independently launchable surfaces. Keep the process/window boundary modular so a separately launchable overlay executable can be evaluated later without duplicating the backend. Do not create a second repository or duplicate the Python runtime.

This is now a first-class architecture requirement for the Tauri host milestone. The first implementation proof must demonstrate independent window lifecycle and shared backend state before investing in rich avatar animation.


## Stage 6 execution update — brokered tools and first-party skills (3 December 2026)

The installed Windows build has user confirmation for the new Calculation skill flow. The skill catalog is versioned and built in; activation is explicit in the desktop UI, and it contributes static guidance only. It cannot load user- or third-party-provided code, add tool handlers, mint approvals or change broker policy. Calculator tool calls remain bounded, broker-audited and subject to the host's default-deny policy. The overlay continues to use the same chat service but does not expose skill selection.

The next candidate is one carefully scoped, read-only system-information capability. First define an allowlisted result schema and data-minimization boundary; do not return user/host identifiers, process inventories, environment values, network identifiers or paths. No shell, PowerShell, subprocess or arbitrary file access. Require exact policy tests and explicit broker audit coverage before exposing it to a model.

### Stage 6 execution update — capability registry and memory v1 (4 December 2026)

Capability declaration is no longer duplicated across chat, policy and handler code. `src/hlna/tools/registry.py` binds a tool's identity, provider schema, risk, exact default-deny policy rule and handler in one `ToolSpec`; `CapabilityBroker` remains the only execution path. This makes the previously planned system-information tool a single registration plus tests rather than a cross-file edit, and it removes the possibility of a tool existing without a matching policy rule.

Persistent memory v1 is implemented as user-owned data: three kinds (`preference`, `fact`, `project`), hard bounds, deterministic local lexical retrieval reused from the vendored ranker, desktop-only inspection and deletion, and prompt injection explicitly labelled as data that may be outdated and cannot grant capabilities. The model cannot write memory; the first adaptive-learning behaviour therefore remains unimplemented by design rather than half-enabled.

Stage 6 is still incomplete: memory conflict resolution, retention, skills beyond the built-in catalog, missions/tasks, delegation and a provider abstraction remain open. Local evidence for this slice: 146 Python unit tests, the Rust host-policy suite and the Vite UI build on Windows. This is not GitHub Actions CI evidence.

### Stage 6 execution update — system-information capability (4 December 2026)

The read-only system-information candidate recorded above is implemented as `system_information.read`, registered through the same `ToolSpec` as the calculator: coarse OS/architecture/CPU/runtime facts only, no arguments, 64-character sanitized values, one exact default-deny policy rule, full audit coverage. Excluded by construction and by a source-level test: usernames, hostnames, identifiers, network addresses, environment values, processes, installed software and filesystem paths; no shell, subprocess, file or network access. No UI or skill was added because the gate for this slice was schema and privacy soundness.

Local evidence: 155 Python unit tests, Rust host-policy suite, Vite UI build on Windows. Not GitHub Actions CI evidence.

Remaining Stage 6 gaps are unchanged: memory conflict resolution/retention, a second provider behind an HLNA-owned abstraction, missions/tasks, delegation and skills beyond the built-in catalog.

### Stage 5 execution update — activity journal and permissions surface (4 December 2026)

The audit journal and the capability surface are now visible to the user, which is the Stage 5 prerequisite for any autonomous work: `activity.list` exposes newest-first capability decisions (effect, risk, host reason, mission/approver placeholders) without fingerprints, request IDs, arguments or secrets, and `permissions.list` exposes exactly the declarations the broker enforces, with no handlers and no invocation path. Both are desktop-only; the overlay is denied.

The journal remains append-only at the storage layer (triggers reject UPDATE/DELETE), so the UI cannot rewrite history. Policy editing and approval minting remain deliberately unexposed: no current tool needs interactive approval, and an approval UI without a tool that requires it would be decoration.

Local evidence: 157 Python unit tests, Rust host-policy suite (5), Rust process bridge (10), Vite UI build on Windows. Not yet GitHub Actions evidence for this commit.

**Product direction recorded:** finish all features as a local-first product on the current testing device before porting to other machines or adding cloud providers. Cloud compatibility is deferred, so no second provider is being designed yet.

### Stage 6 execution update — workspace-scoped read-only file access (4 December 2026)

The assistant can now act on real files without ambient filesystem access. The user grants specific folders; `workspace_files.list` and `workspace_files.read` are brokered tools bound to that grant, returning relative paths only, capped at 200 listing entries and 64 KiB of UTF-8 text, with binary and credential-like files refused. Containment is validated after path resolution, so `..`, absolute paths, drive-qualified paths and symlinked escapes are refused by the same check. Writes, deletion, renaming and execution do not exist in this slice.

Grants are desktop-only IPC; the overlay is denied, so it cannot widen its own access. Every call appears in the activity journal with its exact policy rule.

Local evidence: 172 Python unit tests, Rust host-policy suite (5), process bridge (10), Vite UI build on Windows. Not yet GitHub Actions evidence for this commit.

Next Stage 6 item: missions/tasks v1 — persisted, bounded, cancellable multi-step runs whose steps are visible in the journal.
