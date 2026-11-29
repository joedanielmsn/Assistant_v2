# HLNA Final Foundation Recommendation and Implementation Blueprint

**Planning snapshot:** 30 November 2026  
**Repository:** https://github.com/joedanielmsn/Assistant_v2  
**Status:** Row-Bot v5.4.0 and Apache-2.0 have been approved as the project direction by the user on 30 November 2026. The user's current development environment is Windows-only; immediate implementation and proof-of-fit must be Windows-based. Linux/CachyOS remains a required future target, with hands-on validation deferred until Linux access returns. Staged adoption remains conditional on exact-source/licence verification and focused proof-of-fit. No upstream application code has been copied into this repository.

## 1. Executive recommendation

**Proceed with Row-Bot v5.4.0 as HLNA's approved foundation direction**, subject to exact release-source verification and a focused proof-of-fit before importing code. Keep LaRuche as the fallback candidate, not a second foundation to merge into the product.

This is the best current match for the user's overriding requirement: retain the broad feature vision while keeping idle and background resource use controlled. Row-Bot already combines a mature desktop assistant, agent runtime, model providers, memory, adaptive learning, workflows, browser automation, voice, MCP, channels, integrations, approvals, and Windows/Linux packaging. Its latest release, v5.4.0, was published 29 November 2026 and adds a substantially more complete learning workflow and conversational voice.

The adoption decision is **not** to ship upstream unchanged. HLNA needs a carefully maintained product fork with a small number of high-value owned changes:
1. HLNA identity, visual language, defaults and setup experience.
2. A strict no-telemetry build and privacy policy.
3. A deterministic, fail-closed permission broker and real OS-level sandboxing for untrusted execution.
4. Replacement desktop-automation adapters for Windows and Linux Wayland.
5. Resource-aware service activation and model scheduling.
6. Packaging adjustments for clean Windows and CachyOS installations.

Do not combine whole applications or import unrelated subsystems from every candidate. Start from one coherent, feature-rich foundation and use other projects as references only where they solve a specific gap materially better.

## 2. Candidate decision

### Row-Bot v5.4.0 — preferred foundation candidate

- Repository: https://github.com/siddsachar/row-bot
- License: Apache-2.0.
- Latest release: v5.4.0, published 2026-11-29.
- Immutable release commit: 29f38e47f76e41ba86e866b5d91454f4fd4899c1.
- The release tag object itself is unsigned; the commit it points to is GitHub-verified as signed. Pin the exact commit and independently verify release asset hashes before use.
- Windows x64 installer: 433,819,528 bytes (about 434 MB).
- Linux x86_64 tarball: 819,087,223 bytes (about 819 MB).
- Windows installer is per-user, does not require administrator rights, bundles embedded Python and locked runtime packages, and performs no internet downloads during installation. Node is build-time only. Ollama is optional.
- Linux package bundles Python and application dependencies, installs into user XDG locations and launches in browser mode by default. Native window/tray support is optional and can require GTK/Qt/AppIndicator system libraries. Playwright browser dependencies may still require OS libraries.
- It has the broadest current whole-assistant feature set in the shortlist and an active release cadence.

### LaRuche v1.7.0 — fallback, not co-foundation

- Repository: https://github.com/infinition/LaRuche
- License: MPL-2.0.
- Latest inspected release: v1.7.0, published 2026-09-14; latest inspected main commit is from the same date.
- It is a Rust-centred desktop/server assistant with memory, missions, skills, browser and computer control, voice, messaging, MCP and 89 built-in tools.
- Its Windows setup executable is about 13.9 MB and MSI about 20.5 MB, but the small installer is not evidence that all optional voice/browser/model runtimes are bundled. Its optional Python voice services and external local model server need separate setup.
- It has useful Rust and local-first architecture, but the inspected security paths need replacement: Docker is optional for shell isolation, ordinary execution otherwise inherits host privileges, MCP paths do not consistently pass through the interactive approval policy, and fresh-install API authentication needs additional hardening.
- The release is materially older and the product is still described as beta. Reconsider only if Row-Bot fails the focused Windows proof-of-fit or its fork cost becomes unacceptable.

### Why not a custom shell or a multi-project blend?

A custom Tauri/Rust shell around Row-Bot or LaRuche would add a second application boundary, duplicate lifecycle and permissions, and create ongoing integration work. The user wants to avoid another long custom build-and-debug cycle. Only introduce a separate native shell if a measured limitation of the chosen foundation makes it necessary.

PicoClaw and other lightweight runtimes remain useful references for resource discipline, but do not replace Row-Bot's feature breadth. Sentient's AGPL code is not approved for reuse. No AGPL source is to be copied unless the user explicitly chooses that licensing consequence.

## 3. What HLNA should reuse

Reuse the coherent, mature Row-Bot application wherever it already satisfies requirements. The intended reuse boundary is:

| Subsystem | Initial decision | HLNA-owned work |
|---|---|---|
| Desktop UI and app shell | Reuse | HLNA branding, calm visual language, setup and navigation refinements |
| Agent loop, planning, tool calling and orchestration | Reuse | Resource profiles, policy boundary, focused small-model improvements |
| Model/provider abstraction and Ollama support | Reuse | Keep local-first defaults, explicit cloud routing, model-fit diagnostics |
| Managed llama.cpp support | Reuse selectively | Use one model supervisor; don't auto-download a large model |
| Conversation, task, workflow and checkpoint persistence | Reuse | HLNA data-root naming, backup/export and migrations |
| Memory, FTS retrieval and knowledge graph | Reuse | FTS-first Low Power defaults; embeddings on demand |
| Adaptive Learning | Reuse | HLNA's resource policy, explicit data controls and low-power defaults |
| Skills, MCP, plugins and app catalog | Reuse behind policy | Default-deny, reviewed manifests, isolated execution and lazy activation |
| Browser automation | Reuse | Preserve its separate browser boundary and exact-action approval |
| Voice and speech | Reuse selectively | Push-to-talk default; wake word and cloud voice opt-in |
| Channels and integrations | Reuse selectively | Disabled until configured; load only enabled adapters |
| Scheduling and proactive features | Reuse selectively | No unnecessary background workers; explicit schedules and quiet hours |
| Computer-use driver | Do not ship unchanged | Replace CUA Driver with HLNA's platform-specific automation adapter |
| Shell, code execution and generic MCP process boundary | Do not trust unchanged | Implement OS sandbox and deterministic broker; fail closed |

The source reuse register must identify the exact upstream version, path, license and owned patch for every adopted subsystem. HLNA's project-level licence is Apache-2.0; third-party components retain their own licences and notices. See [LICENSING_POLICY.md](LICENSING_POLICY.md). Keep upstream attribution, Apache-2.0 license and NOTICE obligations intact.

## 4. Mandatory HLNA-owned security boundary

Row-Bot has useful application-level controls: loopback-first access, authenticated sessions, origin/host checks, revocable sessions, scoped grants, per-action approvals and policy snapshots. Preserve and extend these.

However, **an approval is not a sandbox**. Ordinary shell execution, generic MCP stdio processes, plugins and skills can still inherit the host user's operating-system privileges. The optional developer sandbox is not a fresh-install security boundary.

Required design:

1. One HLNA capability broker owns every tool invocation, regardless of whether it originates from chat, workflow, channel, helper agent, skill, MCP or background job.
2. The broker validates identity, target, exact arguments, data scope, side effects, risk class and policy revision. Models never authorize themselves.
3. Default deny for host shell, arbitrary code, filesystem writes outside an explicitly selected workspace, outbound network access by untrusted tools, and unknown MCP tools.
4. Approval is per exact action and target. A change to arguments, target, scope or policy invalidates the approval. If no approver is available, sensitive actions refuse rather than silently proceeding.
5. Generated code and untrusted MCP/plugin processes run in a real OS sandbox with explicit filesystem/network allowlists and CPU, RAM, PID and time limits.
6. Windows implementation must evaluate AppContainer/restricted tokens and Job Objects. Linux implementation must evaluate Landlock, seccomp, namespaces and cgroups. A backend is accepted only after negative tests prove it blocks out-of-scope access. No silent fallback to ordinary host execution.
7. If the sandbox is unavailable, disable that execution class and explain why. Do not reduce security in Low Power mode.
8. Keep the local API loopback-only by default. Remote/LAN access is a separate opt-in with authentication and TLS where applicable.
9. MCP and plugins are disabled until explicitly enabled and reviewed. Discovery does not grant permission to execute.
10. Store secrets in OS credential stores where available; never inject all credentials into arbitrary child processes.

The broker is a deterministic application security boundary, not an LLM prompt or classifier. Model safety scores and refusal behavior are never authorization.

## 5. No-telemetry and privacy policy

The user's no-telemetry requirement is stricter than Row-Bot's current defaults.

### Required changes before any HLNA release

- Disable Row-Bot install statistics by default using ROW_BOT_INSTALL_COUNT=0, then remove the install-count code/UI from the HLNA build so it cannot be accidentally re-enabled.
- Do not ship the upstream CUA Driver integration. Its upstream code sends product events to PostHog after a separate consent flow; a consent dialog does not satisfy HLNA's no-telemetry requirement.
- Do not add analytics, crash-reporting uploads, usage counters, session replay, prompt collection or third-party telemetry SDKs.
- Keep diagnostics and logs local, bounded, user-visible and deletable.
- Update checks may contact GitHub for version metadata and downloads but must not send usage or personal data. Make update checks configurable; manual updates remain available.
- Model catalogs, app catalogs, search, cloud models, live voice, channels and external integrations contact their own services only when the user enables and uses those features. Clearly identify what data leaves the device.
- Local-only mode must not silently fall back to a cloud provider.
- Provide a connection/activity panel that identifies the service, purpose and data category for each external request.

## 6. Adaptive learning and memory

Row-Bot 5.4.0 is now unusually well aligned with the user's Hermes-inspired learning vision.

Its Learning system records the user's own corrections, stopped replies, retries, declined actions and failed steps. It excludes other people's chats, incognito chats, work performed autonomously by the app and secrets; users can exclude a chat. During quiet hours it groups issues, drafts lessons/workflow/skill improvements, tests changes on held-out work, and offers successful changes for approval. Ask First is the default. Experimental practice/strategy trials and personal-model training are separate opt-ins.

HLNA should preserve this feature set but use the following defaults:

- **Low Power (default):** inexpensive correction capture and deterministic metadata only; no scheduled Learning model calls (monthly_token_limit=0); no personal-model training; no experimental practice; changes always require approval.
- **Balanced:** correction capture on; quiet-hours diagnosis/evaluation may run with a user-visible monthly token cap and strict pause-on-user-activity behavior; no personal-model training unless separately enabled.
- **Full:** broader quiet-hours learning within a user-selected budget; experimental learning remains opt-in; personal-model training remains an explicit separate opt-in with a clear hardware/cost estimate.
- All profiles keep the same privacy exclusions, audit history and approval requirements.
- Never allow Learning to change permissions, tools, goals, budgets, hidden tests or the security broker.
- Prefer inspectable lessons and workflows over fine-tuning. The reference laptop's 4 GB GPU is not an appropriate personal-model training target.

Conversation memory extraction, Dream Cycle, document indexing and embedding generation are separate workloads. Keep them independently configurable. Low Power should use deterministic/FTS retrieval first and defer embeddings and model-based extraction until requested or scheduled.

## 7. Model strategy for the reference laptop

Known target: 16 GB system RAM and RTX 3050 Laptop GPU with 4 GB VRAM. The current user model is Qwen3.5-2B Q4 through Ollama, previously configured at 16K.

### Candidate order

1. **Qwen3.5-2B Q4** — general-purpose control model and first local baseline.
2. **Toolcall-2B Q4** — same-size Qwen-derived tool-use alternative. It has promising author-reported function-calling results but a weaker refusal/irrelevance score; only test behind the deterministic broker.
3. **BotPsy-0.8B Q4/Q8** — small specialist candidate for synthetic, generic, non-sensitive tasks only. Its own model card excludes personal/sensitive information, so it must never receive private memory, personal files, messages, credentials or sensitive context.

Use one loaded model at a time in Low Power. Do not add a multi-model resident architecture just to improve benchmark scores. A model switch occurs only between tasks and must be cancellable and safe.

### Row-Bot context constraint

Row-Bot's current readiness layer requires at least 32,000 tokens for Agent Mode and 16,384 for Chat Only. Its compact prompt profile at 32K and below reduces tool-schema and memory overhead, but does not lower the separate Agent Mode readiness gate. The existing 16K setup is therefore Chat Only until configured and measured at 32K.

Qwen3.5-2B supports a much larger native context, but native support does not prove that a 32K KV cache fits alongside the desktop and other GPU workloads. Published third-party Q4 estimates vary. Measure actual VRAM, RAM, first-token latency, tokens/sec, tool-call validity and end-to-end task success. Do not promise smooth 32K Agent Mode on a 4 GB GPU before measurement.

If local 32K agent use is too heavy, keep 16K local Chat Only and offer a clearly selected stronger/cloud route for complex tasks only when the user enables it. Do not silently bypass the readiness gate or misrepresent Chat Only as Agent Mode.

## 8. Resource profiles and service lifecycle

The feature set remains available in every profile. Profiles control background activity, concurrency and warm resources—not permissions or feature access.

| Area | Low Power (default) | Balanced | Full |
|---|---|---|---|
| Model residency | One model; unload promptly after idle | One model; longer warm window | One or more only if measured headroom supports it |
| Active agents | One | Small bounded queue | Bounded parallelism with explicit cap |
| Inference | One request at a time | Small bounded queue | User-configurable bounded concurrency |
| Agent graph | Load on first agent task | Prewarm only when useful | Optional prewarm |
| Embeddings | FTS-first; on demand | CPU/on-demand or local model | Optional warm indexer |
| Memory extraction | On demand / explicit schedule | Quiet-hour bounded | Quiet-hour bounded |
| Dream Cycle | Off by default; manual | Quiet-hour opt-in | Quiet-hour opt-in |
| Learning | Cheap capture; model calls off by default | Capped quiet-hour analysis | User-selected budget |
| Browser | Start only for a task | Same | Same |
| MCP/plugins | Only enabled server/tool; launch on demand | Same | Same |
| Voice | Push-to-talk | Push-to-talk; optional short warm window | Wake word opt-in |
| Screen awareness | Off | Off until selected | Opt-in, visible, stoppable |
| Channels | Only configured channels | Same | Same |
| Schedules | Start only when schedules exist | Same | Same |
| Gaming/Focus | Suspend background inference/indexing; prioritize foreground | Same | Same |

Additional lifecycle rules:
- Keep one shared agent loop and one model supervisor. Avoid separate always-on planner, reflection and embedding models.
- Start workers only when their feature is enabled and has work to do; stop them when idle.
- Lazy-import channel adapters only when configured.
- Defer agent-graph prewarm, app-catalog prewarm, embedding prewarm and plugin/MCP discovery until needed.
- Do not start Dream Cycle, periodic memory extraction or Learning reflection in Low Power unless explicitly scheduled.
- Do not start a workflow scheduler if there are no scheduled workflows.
- Reduce monitoring cadence and keep expensive object-count/diagnostic walks manual.
- Gaming/Focus mode pauses background inference, embeddings, voice wake-word and screen awareness. Foreground responsiveness takes priority.
- Do not use tight polling loops when OS events or existing scheduler signals suffice.

## 9. Desktop automation and screen awareness

Keep browser automation separate from general desktop control.

### Windows

- UI Automation (UIA) for accessible controls and semantic element targeting.
- Windows Graphics Capture (WGC) for user-selected visual capture.
- Synthetic input only as a constrained fallback for an explicitly selected foreground target.
- User-visible active state, immediate Stop and session teardown when paused/disabled.
- Screen awareness uses capture only; it does not gain keyboard, pointer or clipboard access.

### CachyOS KDE Wayland

- XDG Desktop Portal ScreenCast for screen/window capture.
- XDG Desktop Portal RemoteDesktop with PipeWire and EIS/libei only when input control is required.
- User-selected screen/window, portal consent, session-scoped permissions and immediate stop.
- Screen awareness uses ScreenCast only and never opens a RemoteDesktop input session.
- Do not install a replacement portal or require X11/XWayland as the primary route.

The upstream CUA Driver is not acceptable for HLNA because its telemetry cannot be disabled/rebranded by Row-Bot. Build or reuse a platform-specific adapter behind a typed HLNA action API.

## 10. Packaging and clean-install plan

### Windows first — current and only available validation platform

The user currently has a fresh Windows-only environment and cannot access the former CachyOS setup. Do not require Linux commands or claim Linux compatibility based on unrun tests. Row-Bot v5.4.0 already provides the strongest starting point: a roughly 434 MB per-user x64 installer, embedded Python and packages, no Node/Python/Git/Docker requirement for the user, and no install-time package downloads. Ollama is optional. The frontend package declares Node `>=24.15.0 <25` and npm `>=11 <12`; the installer build script checks for Node `v24.15.0` exactly. The source installer build also requires Visual Studio Build Tools with the C++ x64 workload, Inno Setup, and Python 3.13.2 by default. These are developer build requirements, not end-user prerequisites.

**One remaining clean-install issue:** Row-Bot's native window uses pywebview and requires the WebView2 Runtime. Microsoft says Windows 11 includes the Evergreen Runtime and most Windows 10 devices already have it, but an installer must still check. Prefer Microsoft's Evergreen Bootstrapper and a per-user install when missing; package the larger standalone Evergreen installer only if offline installation is a supported requirement. Detect both per-user and per-machine runtime registrations. The official distribution guide documents the bootstrapper, standalone installer, and non-elevated per-user installation: https://learn.microsoft.com/microsoft-edge/webview2/concepts/distribution.

Windows packaging acceptance:
- Install on clean Windows 10 and Windows 11 VMs with no Python, Node, Git, Docker or Ollama.
- Detect/install WebView2 when missing; native window must open or use a documented fallback.
- Keep install per-user and no-admin by default.
- Include embedded app runtime and static UI assets; do not fetch Python packages during installation.
- Browser runtime and local model downloads are separate explicit setup actions.
- Verify Authenticode signature and SHA-256 for published HLNA installers.
- If no code-signing certificate is available initially, record that the first public installer may show SmartScreen warnings; do not pretend an unsigned installer is signed.

### CachyOS / Linux second — deferred until Linux access returns

Keep the Linux plan intact, but defer all hands-on validation until the user has a Linux machine available. Row-Bot's Linux tarball is self-contained for its Python application runtime but opens in the browser by default; native tray/window dependencies are optional, and Playwright may require distro libraries. The release's smoke matrix covers Ubuntu, Debian and Fedora rather than CachyOS KDE Wayland.

HLNA Linux acceptance:
- Native KDE Plasma Wayland path with no X11 requirement.
- Package or clearly bootstrap all required system libraries; no user-managed Python/Node.
- Portal screen capture and remote-desktop permission tests.
- Browser automation dependencies installed only on explicit request.
- Test on actual CachyOS KDE Wayland, not just Ubuntu.
- Produce an AppImage or suitable user installer only after dependency/portal validation; don't choose packaging format ahead of evidence.

## 11. Licensing and upstream maintenance

- Row-Bot Apache-2.0 is compatible with a proprietary or open HLNA distribution, provided license, copyright and NOTICE obligations are met. Keep all third-party notices and source attribution.
- LaRuche MPL-2.0 has file-level copyleft implications for modifications to MPL-covered files; it is not the selected base.
- Do not reuse AGPL-3.0-only Sentient code without an explicit user decision to accept AGPL distribution requirements.
- Keep Row-Bot as a named upstream remote and pin the adopted base commit. Preserve upstream history and maintain a written patch queue; avoid silently copying files without provenance.
- Track every owned patch by rationale, upstream path, tests, and whether it can be contributed upstream.
- Do not import new dependencies without license, security, maintenance, and resource review.
- Decide HLNA's own distribution license before the first source import. Apache-2.0 is the simplest alignment with Row-Bot, but the user's intended distribution model remains a user decision.

## 12. Implementation roadmap after approval

### Phase 0 — decision and provenance
- Confirm Row-Bot v5.4.0 as base and the intended HLNA distribution license.
- Create a foundation branch and preserve the pinned upstream commit/history.
- Add an upstream source/patch register and third-party notice inventory.

### Phase 1 — get the unmodified base running
- Build and launch Row-Bot on Windows from the pinned source.
- Verify baseline chat, Ollama, persistence, browser, approvals and one safe read-only tool.
- Do not simultaneously redesign the UI or replace large subsystems.

### Phase 2 — HLNA identity and safe defaults
- Apply HLNA branding, app name, data-root and first-run flow.
- Remove install statistics and CUA Driver.
- Set local-only defaults, no remote access, no cloud fallback, no channel auto-start.
- Add HLNA Low Power profile and lazy-service switches.

### Phase 3 — security foundation
- Implement one capability broker for all tool routes.
- Disable host shell and untrusted MCP/plugin execution until sandbox enforcement passes.
- Add Windows sandbox backend and fail-closed policy.
- Add audit log and exact-action approval UI.

### Phase 4 — useful Windows alpha
- Validate Qwen3.5-2B at 32K Agent Mode on the actual machine/clean VM.
- Compare Toolcall-2B; evaluate BotPsy only on synthetic non-sensitive tasks.
- Integrate browser, voice push-to-talk, memory and learning with Low Power defaults.
- Test one real but harmless end-to-end task and one denied action.

### Phase 5 — Windows installer
- Build a per-user self-contained installer.
- Bundle/check WebView2 bootstrapper.
- Verify clean Windows 10/11 install, update, uninstall, data retention and signature/hash.

### Phase 6 — CachyOS
- Implement and validate KDE Wayland portal adapter.
- Package required libraries and app runtime.
- Validate Ollama, local model lifecycle, browser and portal permissions on CachyOS.

### Phase 7 — broader capabilities and polish
- Enable remaining channels, MCP servers, plugins, scheduling, proactive assistance and optional learning features one by one.
- Measure each service separately and maintain Low Power budgets.
- Add richer Full profile only after measured headroom.
- Keep user-facing changes focused and avoid long unnecessary test cycles.

## 13. Proof-of-fit gates (small and deliberate)

Do not create a large test campaign before the first usable app. Use these gates:

1. **Build gate:** pinned Row-Bot source builds and opens on Windows.
2. **Model gate:** Ollama Qwen3.5-2B passes the readiness probe at 32K, completes a short multi-step tool task, and stays responsive enough on the user's machine.
3. **Resource gate:** record idle app RSS/CPU with no model loaded, active chat, one browser task, and model VRAM/RAM at 32K. No invented hard RAM ceiling before measurement.
4. **Privacy gate:** install stats absent; CUA absent; no telemetry SDK or network request outside explicit user-enabled features.
5. **Security gate:** shell denied by default; unknown MCP denied; no approver means refusal; sandbox negative tests prove isolation.
6. **Installer gate:** fresh Windows 10/11 install with no dev prerequisites; WebView2 preflight works.
7. **Linux gate:** CachyOS KDE Wayland portals and package dependencies pass before claiming Linux support.

A successful build or readiness probe is not proof of safe automation, model quality or performance. Record the outcome for each gate and fix only the failure that blocks the next usable milestone.

## 14. Decisions still needed from the user

Only two user-level decisions block source import:

1. **Foundation approval:** approve Row-Bot v5.4.0 as the starting application, with the replacements and safeguards above, or request the LaRuche fallback review.
2. **HLNA distribution license:** Apache-2.0 is the recommended straightforward choice if the user is comfortable with permissive open-source distribution. If the user wants a different model (for example, proprietary or a copyleft license), decide that before importing and modifying upstream code.

Everything else in this blueprint can be implemented as engineering policy without another round of preference questions. No application code should be copied until these decisions are explicit.
