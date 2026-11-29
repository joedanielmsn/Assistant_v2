# Foundation Comparison — HLNA

**Status:** Final recommendation prepared; Row-Bot v5.4.0 preferred pending user approval  
**Last reviewed:** 30 November 2026  
**Purpose:** Compare candidate projects by the role they could play in HLNA. This is a decision document, not an endorsement or a claim that code has been integrated.

## Upstream maintenance snapshot

Latest tagged release and latest main-branch commit observed on 30 November 2026:

| Project | Latest release | Latest observed commit | Maintenance signal |
|---|---|---|---|
| Row-Bot | 5.4.0 — 29 Nov 2026 | 29 Nov 2026 | Very active |
| Hermes Agent | 0.23.5 — 28 Nov 2026 | 29 Nov 2026 | Very active |
| Sentient | No tagged release found | 8 Nov 2026 | Active; AGPL-3.0-only |
| Plumbq | 0.1.1 — 18 Oct 2026 | 18 Oct 2026 | Active specialist reference |
| LaRuche | 1.7.0 — 14 Sep 2026 | 14 Sep 2026 | Moderate; recheck before fork |
| PicoClaw | 0.3.1 — 3 Jul 2026 | 19 Aug 2026 | Quiet for several months |
| Athen | 0.6.2 — 24 Jul 2026 | 24 Jul 2026 | Quiet for several months |
| Pan-Agent | No tagged release found | 30 Apr 2026 | Stale |

A quiet repository is not automatically unusable, but it increases the maintenance burden of a fork. For a project where the user wants to minimize custom debugging, upstream activity is a meaningful selection criterion. Row-Bot is the strongest current maintenance signal among the broad whole-assistant candidates; Hermes is also active but remains outside the preferred resource profile.

## 1. Decision summary

**Recommendation: Row-Bot v5.4.0 is the preferred foundation candidate, pending explicit user approval; no foundation has yet been selected and no application code has been copied.** LaRuche v1.7.0 is the fallback. The whole-assistant shortlist also includes Sentient and Athen as researched alternatives. Row-Bot is the most feature-complete actively maintained candidate found in this pass, with a mature approval UX, MCP controls, adaptive learning, local voice options and broad integrations. Its Windows installer is about 434 MB, but package size is not runtime cost; idle/active performance on modest hardware is still unmeasured. Athen remains an interesting lightweight Rust/Tauri candidate, but its latest release and main-branch activity were last observed on 24 July 2026, and its MCP/shell sandbox paths have blockers. **PicoClaw** is a possible lightweight Go agent backend with a promising mandatory-approval hook seam, but it lacks a native desktop shell and has been quiet since August. LaRuche and Sentient remain whole-app candidates with previously documented security/licensing caveats. Conduit remains a strong desktop trust-boundary/workspace reference. Pan-Agent and JARVIS remain selective component/Windows references. Operance, Touri and Arapuca are focused action/isolation references.

| Candidate | Best potential role | Current recommendation |
|---|---|---|
| Row-Bot | Complete cross-platform assistant with adaptive learning, approvals, MCP, local voice, browser, computer use and channels | Whole-app finalist; Apache-2.0 and actively maintained; managed llama.cpp runtime is a strong fit; benchmark runtime and replace/harden host shell, Docker-only sandbox and CUA/telemetry paths |
| BotPsy-0.8B | Purpose-trained sub-billion local function-calling model | Model-only specialist candidate; Apache-2.0; 0.53 GB Q4 / 0.81 GB Q8 GGUF; strong published small-model tool-use results, but English-first, thinking-required, weak deep research and not intended for personal/sensitive data; evaluate only on synthetic/non-sensitive low-risk workflows |
| PicoClaw | Ultra-light Go agent backend, channels, MCP, cron and procedural self-evolution | Backend contender; needs mandatory Rust ToolApprover hook, sanitized process-hook environment and hardened execution routes; no native desktop shell |
| Athen | Lightweight Rust/Tauri personal assistant; Ollama/llama.cpp; native Windows and CachyOS packages | Lightweight native candidate; latest release/commit observed 24 July 2026; alpha, feature gaps and exact-action security broker need validation |
| LaRuche | Complete Rust/Tauri personal assistant | Serious whole-app candidate; permission semantics and direct MCP/CLI dispatch require security-core replacement |
| Sentient | Complete personal assistant with shared approval loop | Serious candidate/reference; AGPL-3.0-only, alpha, plan-level task consent and unattended-route gaps require resolution |
| Conduit | Rust-owned desktop trust boundary and workflow workspace | Security architecture reference or conditional shell base; not a complete personal assistant |
| Pan-Agent | Tauri/React + Go app and Windows automation | Selective donor; bot approval bypasses and Wayland gaps |
| JARVIS | Windows assistant UX and native automation | Windows-only reference; approval gaps and no polished installer |
| Operance | Typed OS action registry | Narrow action-layer reference; KDE-focused and MCP confirmation flaw |
| Touri | Isolated coding-agent workspace | Sandbox/workspace reference, not general assistant |
| Arapuca | Cross-platform process sandbox | Promising Apache-2.0 candidate; too new for trust without Windows/Linux integration tests |
| Goose / oi-kit | Agent runtime | Earlier candidate; retain only if renewed comparison shows a clear advantage |
| sherpa-onnx | Offline voice primitives | Optional subsystem candidate |
| Screenpipe | Screen context capture | Not core; optional only after licensing/performance review |

See [BOTPSY_SMALL_AGENT_MODEL_AUDIT.md](BOTPSY_SMALL_AGENT_MODEL_AUDIT.md) for the BotPsy specialist-model assessment. See [LOCAL_AGENT_MODEL_COMPARISON.md](LOCAL_AGENT_MODEL_COMPARISON.md) for Qwen3.5-2B, Toolcall-2B and BotPsy trade-offs. See [CANDIDATE_EXPANSION_AUDIT.md](CANDIDATE_EXPANSION_AUDIT.md), [SANDBOX_RUNTIME_RESEARCH.md](SANDBOX_RUNTIME_RESEARCH.md), and [UNATTENDED_EXECUTION_AND_APPROVAL_AUDIT.md](UNATTENDED_EXECUTION_AND_APPROVAL_AUDIT.md) for source-level evidence. See [ROW_BOT_FOUNDATION_AND_SECURITY_AUDIT.md](ROW_BOT_FOUNDATION_AND_SECURITY_AUDIT.md) for Row-Bot's approval, MCP, shell, sandbox, computer-use and resource analysis. See [ROW_BOT_ADOPTION_PLAN.md](ROW_BOT_ADOPTION_PLAN.md) for the conditional adoption plan and proof-of-fit gates. See [LIGHTWEIGHT_RUNTIME_AND_ADAPTIVE_LEARNING_CANDIDATE_AUDIT.md](LIGHTWEIGHT_RUNTIME_AND_ADAPTIVE_LEARNING_CANDIDATE_AUDIT.md) for Athen, PicoClaw, Row-Bot, Sinapsis and DreamCycle.

## 2. Pan-Agent

**Potential role:** Start from an existing complete assistant rather than assembling every subsystem.

Reported strengths worth validating:
- Go backend with Tauri/React desktop application.
- Existing agent loop, tool catalogue, profiles, skills, scheduling, local persistence, and provider integration.
- May offer a relatively direct path to a working product.

Risks and questions:
- Confirm authoritative upstream: the GitHub mirror may not be the canonical development location.
- Inspect current maintenance, release status, issue backlog, and exact license at the candidate revision.
- Audit local API binding/authentication and trust boundaries. A localhost-only service is not automatically safe against other local processes.
- Linux desktop control has been described as X11/XWayland-oriented rather than fully native Wayland. Verify exact current behavior.
- Determine whether the shell, backend, database, and tool registry can be cleanly branded and adapted without a long fork.
- Confirm Ollama behavior, clean packaging, Windows support, process lifecycle, and resource use.

**Decision condition:** Choose Pan-Agent if its existing app is stable, secure enough to harden, compatible with the target platforms, and substantially reduces time to a useful release. Retain the Go backend if it is the best working engine; do not rewrite it in Rust for aesthetic consistency.

## 3. Goose and oi-kit

**Potential role:** Reusable runtime under an HLNA-owned desktop shell.

Why it deserves a serious evaluation:
- Goose is an established agent application with desktop/CLI/API forms, MCP extensions, local model support, and security controls.
- oi-kit exposes Rust runtime building blocks that may fit an HLNA/Tauri architecture without adopting Goose's entire product UI.
- The runtime's operation/state-machine approach may provide useful hooks for approval, validation, external events, cancellation, and session management.

Questions:
- Which oi-kit crates are stable and intended for external embedding?
- Can HLNA supply its own session storage, event persistence, and UI?
- Are approvals enforced at the operation/tool boundary or merely represented as UI prompts?
- Can actions be interrupted reliably, including child processes?
- What are the extension/tool APIs and license obligations?
- What is the integration and packaging cost compared with retaining Pan-Agent's existing backend?
- Does the runtime support the required local model/provider behavior without excessive custom adapters?

**Decision condition:** Prefer oi-kit if the embeddable Rust runtime is genuinely reusable, provides the lifecycle/policy hooks HLNA needs, and avoids importing a second desktop app. Do not choose it solely because Rust matches the host language.

## 4. Open Interpreter Workstation

**Potential role:** Durable workspace and task-execution patterns.

Potentially valuable concepts:
- Separate agent runtime from workstation shell.
- Local/remote execution backends.
- Explicit read-only/read-write modes and workspace scoping.
- Durable goals and reconnectable work.
- Versioned publication or output interfaces.

Questions:
- Which features are independently reusable and which are coupled to its runtime?
- What isolation is used on Linux and Windows?
- Can workspace boundaries be enforced outside model instructions?
- What are the license and dependency obligations for each selected component?
- Does it duplicate the chosen agent runtime or browser/computer-use engine?

**Decision condition:** Reuse a small, well-bounded subsystem only if it improves workspace safety or durable work without introducing a second orchestration stack.

## 5. Nod

**Potential role:** Security architecture reference and selective computer-use component evaluation.

Lessons to carry into HLNA:
- Enforce policy server-side/outside the model.
- Treat browser, app, and tool output as untrusted data.
- Keep secrets outside prompts and untrusted execution.
- Require explicit authorization for sensitive actions.
- Record actions and make computer-use stop controls visible.
- Separate trusted orchestration from untrusted execution environments.

Reasons not to adopt the full stack by default:
- Its stack is materially different from the desired Rust/Tauri/local-first architecture.
- It brings a heavier service/database/runtime footprint.
- Telemetry defaults and data flows require careful review.
- Linux Wayland limitations have been reported for some window-management actions.
- Security labels, approvals, and sandboxing must be examined in code rather than accepted as marketing claims.

**Decision condition:** Translate the security model into HLNA requirements. Import a component only if its boundary is clear, its license is compatible, and it does not duplicate HLNA policy.

## 6. Personal Jarvis

**Potential role:** Feature and workflow donor.

Study:
- Specialist/persistent agents.
- Delegation and handoff.
- Routines and scheduled tasks.
- Personal wiki/knowledge concepts.
- Voice and assistant interaction patterns.
- Skill or extension workflows.

Important caution: multiple unrelated projects use the name “Personal Jarvis.” Pin the exact upstream repository and revision before reviewing code. Verify the license at the chosen revision and for each module; repository history may contain license changes.

**Decision condition:** Borrow separable ideas or modules only. Avoid importing a second desktop shell, Python runtime, memory database, or agent engine wholesale.

## 7. SenClaw and smaller Rust projects

SenClaw is worth tracking because its Rust daemon, local-first posture, Flutter desktop, SQLite, permission model, scheduling, and multi-agent DAG concepts overlap with HLNA's goals. Taurus AI Shell and Zanto are useful experimental references for Rust/Tauri, Ollama, MCP, and approval UX.

These projects should not become foundations until their maturity, security, platform support, release process, and maintenance are stronger than the leading candidates. Small repositories can still contain useful isolated ideas.

## 8. Voice and screen context

### sherpa-onnx
Promising independent subsystem for offline speech recognition, TTS, VAD, and related audio processing. Evaluate runtime footprint, model quality, supported languages, model licenses, and packaging separately. Keep voice optional.

### Screenpipe
Do not make it a core dependency. Its current licensing/redistribution terms have changed from older releases, so review the exact version and commercial redistribution rights. Continuous capture may also be too expensive for the target hardware and can create privacy complexity. Prefer a later optional screen-context module with explicit opt-in and strong controls.

## 9. Browser and computer-use choice

Choose one primary browser automation engine after source inspection. Compare:
- Pan-Agent's built-in browser/tool implementation.
- Nod's computer-use/browser approach.
- Browser Use as an independent candidate.
- Open Interpreter's execution/workspace boundary where relevant.

Do not combine several engines. Browser automation and OS computer control are separate capabilities. Validate native Wayland, XWayland, X11, and Windows independently. A capability that is unavailable on one platform should be clearly disabled or described, not silently simulated.

## 10. Weighted decision rubric

Score each candidate 1–5 and attach evidence or a source link. Do not score a criterion without inspecting the implementation or reliable documentation.

| Criterion | Weight |
|---|---:|
| Existing usable functionality / time saved | 20 |
| Security and permission enforcement | 15 |
| Maintainability and code boundaries | 12 |
| Linux platform compatibility, including Wayland | 12 |
| Windows support | 8 |
| Local model/provider support | 8 |
| Persistence, cancellation, and durable work | 8 |
| Packaging and fresh-install experience | 7 |
| Resource footprint | 5 |
| License and provenance clarity | 5 |
| **Total** | **100** |

A high score cannot override a disqualifying license, unsafe authority model, or unacceptable platform limitation. Record unknowns as unknown, not as neutral scores.

## 11. Focused proof-of-fit

Run the same small proof for the two finalists:
1. Launch on the target Linux environment.
2. Connect to the existing local Ollama service.
3. Complete a basic conversation.
4. Invoke a harmless read-only tool.
5. Trigger an approval and verify that the tool cannot proceed before approval.
6. Change the arguments and confirm the previous approval does not authorize the changed action.
7. Cancel an in-progress operation and confirm child work is stopped or safely contained.
8. Persist and reopen the session.
9. Package a minimal runnable build or demonstrate a credible bundling path.
10. Record memory/CPU/VRAM behavior at idle and during the proof.

Reuse upstream tests. Do not build all HLNA features during this spike.

## 12. Decision record template

For the chosen foundation, record:
- Candidate and authoritative upstream URL.
- Exact commit/tag and date inspected.
- License and third-party obligations.
- Selected components and exact source paths.
- Components explicitly excluded.
- Required patches and adapters.
- Platform limitations.
- Security gaps and mitigations.
- Packaging plan.
- Evidence from the proof-of-fit.
- Fallback candidate and trigger for switching.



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


## Windows-first execution update — 29 November 2026

The user's currently available development environment is Windows, so the first proof-of-fit and first usable HLNA milestone should target Windows. CachyOS/Linux remains a required platform; defer hands-on Linux/Wayland validation until the user regains access to that machine.

### New evidence: Interpreter Workstation computer-use platform split

The current Workstation source registers its Computer Use driver on Windows, macOS, and Linux. Its platform description identifies Windows UI Automation for Windows and X11 plus accessibility for Linux. This makes Workstation more relevant to the immediate Windows-first proof than the earlier high-level platform uncertainty suggested, while leaving the CachyOS/Wayland question unresolved.

The inspected package.json reports public version 0.2.270, Node >=22 <23, pnpm >=9 <11, and a build chain that includes Bun, Rust/Cargo, Git submodules, and downloaded runtime assets. Its own scripts include Windows-specific CUA smoke tests and Windows workspace tooling. This is evidence of real Windows investment, but the toolchain and runtime downloads remain a substantial adaptation/build cost.

### Revised first proof sequence

1. On Windows, launch the candidate using its documented release/build path.
2. Connect to a local Ollama instance and complete a basic chat round-trip.
3. Run one harmless, read-only tool.
4. Verify that a sensitive tool cannot execute before an explicit approval.
5. Change the arguments and verify the old approval no longer authorizes the changed action.
6. Cancel an in-progress operation and inspect child-process behavior.
7. Persist and reopen the session.
8. Confirm an installer or credible fresh-install bundling route.
9. Record idle and active resource use on the available Windows hardware.
10. When CachyOS access returns, repeat only the platform-specific packaging and desktop-control checks, including explicit X11/XWayland/Wayland distinctions.

Do not run a full feature build or broad test suite merely to compare candidates. Reuse upstream Windows tests and release artifacts where possible; the first spike should answer the highest-risk integration questions.

### Rubric sequencing

For the immediate Windows-first decision, raise Windows support and packaging to the top tier of practical criteria for the first milestone. Keep Linux/Wayland compatibility as a release gate rather than treating its temporary inability to test as a negative score. Unknowns remain unknown until inspected.


## 13. Windows-first follow-up — deeper source evidence (29 November 2026)

The latest source pass sharpens the trade-offs:

| Candidate | Strongest verified advantage | Main unresolved cost |
|---|---|---|
| Interpreter Workstation | Structured approval grants bound to owner, capability, workspace, window/session and target scope; official Windows release provenance and Authenticode signing | Electron + Node/pnpm/Bun/Rust/submodules + pinned OIX/runtime downloads; Linux native Wayland still unproven |
| Pan-Agent | Tauri v2 + React + Go; native Windows user32 tools; compact NSIS/MSI packages | Canonical GitLab source could not be fetched; localhost API unauthenticated; credentials in plaintext .env; unsigned installers; approval patterns are not a full policy engine |
| Goose / oi-kit | Explicit Rust embedding API with host-owned sessions/effects, ordered operations, optional approval operation, cancellation lifecycle and Ollama provider | oi-kit-agent is alpha-versioned; host must build product services and policy; cancellation cannot undo or stop all already-started external/blocking work |

### Important implementation details

**Interpreter Workstation**
- Official release v0.2.264 is tied to commit `e22af82b1ff32fb61f4c827e091733d28626bf03`.
- Release documentation requires Authenticode signatures for Windows installers and publishes checksums, SBOM and build provenance.
- The source's approval architecture explicitly avoids a second approval queue and uses a structured grant key. Per-agent permissions narrow, rather than expand, global ceilings.
- Windows UI Automation is an explicit CUA target. This is stronger evidence than merely seeing a Windows build artifact.
- The build still has a substantial dependency/download chain; a ready-made installer is much easier for the user than adapting its full source tree.

**Pan-Agent**
- Canonical GitLab was inaccessible during this pass. The GitHub mirror's declaration that it is the mirror is not sufficient to close provenance.
- Current docs confirm unsigned Windows packages and possible SmartScreen/Defender friction.
- Its approval logic is useful for shell-command triage and interactive confirmation, but the maintainers describe it as a safety net rather than a security boundary.
- Treat its API and secret-storage model as blockers until redesigned and verified.

**Goose / oi-kit**
- At inspected revision `c546eaa1cd02696e4cd628e203df51429e158175`, workspace is Apache-2.0, version 1.61.0, Rust 1.95 minimum; `oi-kit-agent` is `0.1.0-alpha.16`.
- The host defines `ToolApproval` and inserts `ToolApprovalOperation`; without that, tools execute without approval.
- Cancellation finalizes in-flight tool requests, but dropping a future cannot undo external effects or stop blocking work already started. HLNA must own child-process lifecycle and external-action recovery.

### Provisional direction (not a foundation selection)

Keep **Interpreter Workstation** as the strongest ready-made Windows policy/workstation candidate; keep **Pan-Agent** as the strongest Tauri/React reuse candidate only if canonical provenance and security remediation become credible; keep **oi-kit** as the fallback if HLNA should own the shell and accept more integration work.

Do not combine their agent loops or approval queues. If Workstation is selected, reuse its OIX runtime and workstation policy as one coherent system rather than adding Goose or Pan-Agent orchestration. If Pan-Agent is selected, replace or harden its local API, secrets and permission boundary before exposing broad tools. If oi-kit is selected, HLNA owns the full host policy and persistence design.

No candidate has passed the focused Windows proof-of-fit yet. No application code has been changed or merged.


## 14. Installer size and refreshed Pan-Agent assessment (29 November 2026)

### Measured release package sizes

| Candidate | Latest Windows installer observed | Release recency | Assessment |
|---|---:|---|---|
| Interpreter Workstation v0.2.270 | 793.1 MiB | 29 Nov 2026 | Current, integrated and verifiable, but exceptionally large |
| Pan-Agent v0.6.6 | 21.6 MiB NSIS / 24.8 MiB MSI | 30 Apr 2026 | Lightweight, but unsigned and older public desktop release |
| Goose v1.61.1 | 155.9 MiB setup | 26 Nov 2026 | Mature standalone option, but not an embeddable HLNA shell |

Workstation's repository build explicitly downloads pinned OIX, pdfcpu and Qwen ASR runtime assets. Exact installer-size attribution remains unverified; the 793 MiB number is the measured release artifact size, not a guess about its contents.

### Pan-Agent re-evaluation
Pan-Agent's current source documents more advanced work than the earlier quick audit:
- OS keyring and HMAC redaction package.
- Action journal, snapshots, reversers and recovery endpoints.
- Durable task runner with CAS/heartbeat reaper.
- Cost budgets and a task-grouped History UI with reversible/audit-only lanes.
- Windows keyring backend and native Windows paths.

But important boundaries remain:
- Its local API deliberately disables auth on loopback and treats localhost binding as its trust boundary. The security manual warns against exposing it on other interfaces and acknowledges prompt-injection/exfiltration limitations.
- The recovery design is not universal undo: browser form submissions are audit-only; some large or unsupported filesystem operations are audit-only.
- The design docs are not proof that every primitive is wired into every tool. Audit concrete call paths before adoption.
- The latest public release remains v0.6.6 from 30 Apr 2026; source development is active, but the release gap matters for a foundation decision.
- Windows setup is around 21.6 MiB, but the maintainers document SmartScreen/Defender warnings and no Authenticode signature. Detached .sig assets are not Windows code signing.

### Revised provisional recommendation
For HLNA's lightweight, local-first product, **Pan-Agent now deserves the first focused source proof**, provided canonical GitLab provenance can be verified and the localhost trust boundary is acceptable or replaced. Interpreter Workstation should be the reference for permission architecture and a fallback if the large installer can be modularized. Goose/oi-kit remains the Rust embedding fallback.

Do not fork Pan-Agent yet. First verify the canonical GitLab source and audit its tool dispatch → approval → execution → recovery path for Windows. No code copied or merged.


## 15. Pan-Agent permission-path audit (29 November 2026)

The current source confirms a real interactive approval round-trip in the desktop chat path, but it is not universal:
- Explicitly gated tool names are terminal, filesystem, code_execution, browser and interact. Each gated call gets a fresh approval record tied to session/tool/arguments and waits before dispatch.
- Any tool name outside that fixed set dispatches without the approval gate. The classifier's unknown-tool Safe fallback is not a substitute for a global capability policy.
- interact is gated but has no dedicated classifier branch, so it receives the default Safe classification label even though the user approval wait still occurs.
- The messaging-bot agent loop directly dispatches tools and explicitly auto-approves them. HLNA must not inherit that behavior.
- Recovery routes, Journal, Snapshotter, Registry and reversers are wired into the gateway. Filesystem/shell recovery has limits; browser forms and SaaS actions are audit-only by design. Exact coverage of every mutating tool still needs to be traced.
- Middleware has Host/Origin validation and optional bearer token support, but default loopback mode remains unauthenticated. It is a single-user local trust model, not protection from arbitrary local processes.

**Selection consequence:** Pan-Agent remains the leading lightweight candidate, but only conditionally. The first proof must audit all registered tool names, ensure default-deny permission enforcement, disable implicit bot approval, and verify journal receipts for each mutating tool. The 21.6 MiB installer advantage does not override these security requirements.


## 16. Pan-Agent complete tool inventory, source freshness and provenance (29 November 2026)

The current mirror snapshot (main HEAD 14555a81eb1bba3b02a42173ff2a44c077b9500e) registers 24 tools. Only five are in the desktop chat approval allowlist: terminal, filesystem, code_execution, browser and interact. This leaves direct Windows keyboard/mouse/window control, screenshot/OCR, persistent memory, scheduled jobs, skill mutation, and several network/provider operations outside the approval round-trip. The chat dispatcher dispatches any registered name not in the allowlist. This makes Pan-Agent's present policy default-allow for a meaningful set of capabilities.

The risk classification for interact is also wrong/incomplete: it is gated but approval.Classify returns Safe by default because it has no interact-specific branch. Its router can select direct API, accessibility, vision or coordinate-based desktop interaction. The standalone keyboard/mouse/window_manager tools are not gated at all.

Recovery is not universal. The journal supports FS write/delete, shell, browser form and SaaS receipts, but the inspected handlers for keyboard, mouse, window manager, screenshot/OCR, memory, cron and skill management do not demonstrate receipt creation. Browser form/SaaS operations are audit-only by design; unsupported snapshots may also be audit-only. The tool settings API marks all registered tools enabled and the toggle handler returns 501, so the visible settings surface is not a working capability-disable mechanism.

Provenance remains an open gate: the README says GitLab is canonical and GitHub is a mirror; GitLab itself could not be inspected, so exact source parity cannot be claimed. GitHub main HEAD and v0.6.6 are dated 30 Apr 2026. The README calls Phase 13 in progress, but the Phase 13 design file labels it planned/design-only with no implementation as of 26 Apr 2026. Treat the release as stale until a newer signed/tagged release and its corresponding source are verified.

**Updated ranking:** Pan-Agent still leads on installer footprint and reuse potential, but loses its “near-ready lightweight base” advantage unless the capability model is hardened. Workstation remains the permission architecture reference; oi-kit remains the Rust-embedding fallback. Do not select a foundation based on package size alone.


## 17. Interpreter Workstation package composition and realistic slimming options (29 November 2026)

The current v0.2.270 Windows installer is 831,623,816 bytes (about 793.1 MiB). Source inspection shows this is not a bundled Qwen model issue: the Windows build skips the Qwen ASR binary and uses Moonshine for voice. The build pins OIX rust-v0.0.65; its Windows x64 runtime package archive is 249.7 MiB compressed and contains the core OIX package structure (binaries, Codex metadata/path/resources). The installer also includes pdfcpu, JS REPL runtime/dependencies, browser-extension relay/dependencies, simple-interface runtime/dependencies, and Electron application resources.

A bootstrap installer could download OIX and selected runtimes on first launch, reducing the initial installer but not total download/storage. Some auxiliary runtimes may be candidates for optional components, but no evidence yet proves they can be removed without breaking the app. Removing/replacing OIX is not a simple size optimization; it means changing the agent runtime and recreating host integration. Workstation's package size remains a major mismatch for HLNA's resource-efficient goal.

**Recommendation unchanged:** keep Workstation's structured permission/runtime architecture as a reference. Do not choose it as HLNA's whole-app base unless a measured modular build demonstrates a much smaller usable base package.


## 18. Pan-Agent registered tools versus actual desktop chat exposure (29 November 2026)

The previous tool-surface audit identified 24 registered tool names and five names in the backend desktop-chat approval allowlist. A frontend trace adds an important qualification: the built-in desktop Chat.tsx sends only messages, stream=true and session_id; it does not send the optional tools array. The gateway accepts a Tools array from API clients and forwards it to the LLM provider unchanged. Therefore the inventory is the registered/catalogued capability surface, not proof that all 24 tools are currently exposed to the model in the stock desktop chat UI.

The /v1/tools endpoint and /tools slash command list registered tools, but the UI catalog is not a tool-schema injection mechanism. The toggle handler is 501 Not Implemented. API clients that do provide tool definitions can reach the backend execution path, where only terminal, filesystem, code_execution, browser and interact are gated. Every other registered name can be dispatched without that approval round-trip. The bot agent loop's direct-dispatch path remains present; it currently passes nil tool definitions, so actual reachability is conditional, but returned tool calls bypass executeToolCall.

**Revised risk statement:** Pan-Agent has a weak backend policy boundary for tool-enabled API callers and an unimplemented tool-toggle surface. The default desktop UI appears not to pass tool schemas to the LLM at present. This is a meaningful clarification, not a reason to omit the policy remediation requirement.


## 19. Goose Desktop whole-app option versus oi-kit embedding (29 November 2026)

Goose should be evaluated as two separate reuse paths: (A) reuse the complete Goose Desktop + Rust Goose CLI/ACP backend, or (B) embed the oi-kit agent/provider crates inside an HLNA-owned Tauri shell.

**Whole-app strengths**
- Latest release v1.61.1 (26 Nov 2026); Windows setup 155.9 MiB; Apache-2.0.
- Rust agent backend, React desktop UI, MCP extension system, broad provider support, Ollama and in-process local inference.
- Built-in security/egress/adversary/permission/repetition inspection pipeline and integrated oi-kit approval operation.

**Whole-app mismatches**
- Desktop shell is Electron 45 + React, not Tauri.
- GooseMode defaults to Auto, and new session rows default to auto. Auto mode explicitly allows every tool call. HLNA must change the default to SmartApprove/Approve and remove or tightly restrict Auto.
- The built-in Computer Controller extension is disabled by default and its official documentation describes macOS automation via Peekaboo; it is not a Windows desktop-control solution. Windows CUA would need an alternative extension/adapter.
- CLI default features include telemetry and OpenTelemetry. The app has PostHog telemetry with explicit opt-in and frontend analytics currently disabled, but HLNA's strict no-telemetry requirement still calls for a custom build with telemetry/OTel excluded.
- The oi-kit agent API is still 0.1.0-alpha.16; embedding it directly means HLNA must supply storage, effect handling, permissions, host tools, UI and packaging.

**Comparison consequence:** Goose Desktop deserves to join Pan-Agent and Interpreter Workstation as a whole-app candidate. Goose/oi-kit is also the most credible Rust-native runtime path if HLNA keeps its own Tauri shell. Do not treat the whole app and the embedded crate as interchangeable. No selection yet.


## 20. Updated Pan-Agent whole-app assessment and candidate blend

A source trace now shows that Pan-Agent's stock desktop Chat.tsx does not send tool schemas, and the gateway does not populate them. Its /v1/tools catalog returns names/descriptions only; the UI's toggle endpoint is 501. The 24 registered tools are available to callers that explicitly submit function definitions, but the normal desktop chat does not currently wire those definitions into the LLM request. This means Pan-Agent is not a ready-made full PC assistant in its stock desktop experience.

**Revised ranking**
1. **Goose Desktop** — strongest current whole-app candidate to evaluate next: active release, Rust agent backend, broad providers/local Ollama, MCP extensions and integrated inspection/approval pipeline. Required changes: default Auto mode to SmartApprove/Approve, remove Auto for ordinary HLNA sessions, compile telemetry/OTel out, and add Windows computer-control tools.
2. **Goose oi-kit in an HLNA Tauri shell** — best architecture match if retaining Tauri/Rust is more important than avoiding integration work. API is alpha and HLNA must own host/persistence/policy/tools/UI.
3. **Pan-Agent components** — useful source for a small Tauri/React shell and Windows-native Go PC-control handlers, but not an unmodified whole-app foundation. Wrap selected handlers as MCP tools and let Goose's permission engine gate them.
4. **Interpreter Workstation** — strongest permission/runtime reference but its ~793 MiB Windows installer is a poor fit unless a genuinely smaller modular build is proven.

This is a provisional source-reuse blend, not a foundation selection. It keeps one agent engine (Goose/oi-kit), one permission queue, and one Windows CUA tool server; do not run Pan-Agent and Goose agent loops together. No code copied or merged.


## 21. Expanded candidate search (29 November 2026)

The foundation search is deliberately reopened. The user's priority is the best practical HLNA product; earlier Tauri/Electron, language and framework preferences are not hard constraints.

New candidates materially change the comparison:
- **Sentient** is the strongest new personal-assistant architecture candidate: one agent loop shared by chat, tasks, subagents, proactivity and voice; role-specific local models; SQLite/FTS/vector memory; OS keychain; per-tool risk functions; approval policies; browser risk handling; global stop. Its own verification records Windows 11 real-PC flows on 15 GB RAM and RTX 4060 8 GB using Ollama Qwen3 8B. It is still alpha, Electron/Python, AGPL-3.0, and has no prebuilt signed Windows installer in the inspected README. Its resource profile on HLNA's smaller 4 GB GPU and small local model is unproven.
- **Conduit** is the strongest new Tauri/Rust candidate: local-only mode, Ollama, keychain-backed secrets, SQLite, MCP consent/supervision, agents, helpers, scheduled work, durable workflows and an approval inbox. It is v1.0.0-rc.40, AGPL-3.0-only and unsigned. Its current computer-use capability is command/file work in a chosen folder (Windows folder confinement documented), not full desktop control.
- **Personal Jarvis / Dodaios** is a broad whole-assistant candidate with local models, MCP, agents, routines, memory/wiki, browser and computer use. Its computer-use documentation says Windows/macOS/Linux X11 are supported, while Wayland is refused. Exact build, dependency, resource and policy source audits remain necessary. Current README says Apache-2.0; releases through 1.6.0 retain MIT, so check the exact source revision and component licenses.
- **Monaw** is a useful Windows permissions/sandbox reference: layered profiles, access grants, approval tickets, MCP policy, workspace diffs and Docker enforcement that fails closed. It is Windows-focused and Electron/Python; advisory host modes are not true isolation.
- **NOVA** has an unusually complete Windows installer story (bundled Python, DPAPI, user-mode install and data-retention uninstaller) but its small public footprint and security maturity need verification. Its reported installer is 353.72 MB, so it is a packaging reference, not a lightweight base.

### Revised research priority (not a selection)
1. Sentient
2. Conduit
3. Personal Jarvis / Dodaios
4. Goose Desktop
5. Goose oi-kit embedded in Tauri
6. Monaw (selective Windows security components)
7. Pan-Agent (selective Windows automation components)
8. NOVA (packaging reference)
9. Interpreter Workstation (policy/runtime reference; ~793 MiB Windows installer)

The full evidence, caveats and next source-audit checklist are in [CANDIDATE_EXPANSION_AUDIT.md](CANDIDATE_EXPANSION_AUDIT.md).

**Important:** This broadens the candidates but does not select a foundation. Do not preserve the current shortlist for convenience. Compare actual code paths, tests, licensing, installer footprint, local-model performance and platform support before making a choice. Keep exactly one active agent loop, one policy boundary, one canonical memory store and one primary browser/computer-use strategy.


## 22. LaRuche and second-wave candidate update (29 November 2026)

**LaRuche** is now a leading Tauri/Rust whole-app candidate: 17 Rust packages, a Rust agent loop, SQLite/FTS memory, Ollama/llama.cpp, missions/schedules/watchers, 89 built-in tools, native Windows desktop control, Chrome extension, and a measured 13.2 MiB Windows NSIS installer (19.5 MiB MSI). Linux DEB is 22.6 MiB. The repository reports 741 tests and CI; license MPL-2.0. Latest release v1.7.0 is 14 Sep 2026, while main has newer activity.

However, the source audit found material security gaps:
- Chat approvals live in the Butinage bridge, not the registry. The MCP server and CLI call the registry directly, bypassing the agent approval broker. MCP token authentication is off by default.
- Smart approvals are enabled by default and an auxiliary model can approve a sensitive action without a human. Unattended calls are permissive by default unless strict mode is enabled.
- Approval persistence is by pattern class, broader than HLNA's exact-action requirement.
- Shell and Python execution use the host by default; Docker isolation is opt-in. MCP and CLI paths bypass the chat approval gate.
- Native Wayland support remains unproven; Windows accessibility-tree support is explicit.

Therefore LaRuche is the strongest technical-fit candidate for a Windows-first Tauri/Rust product, but it is not security-cleared. It is only viable if HLNA's first adaptation establishes one universal capability broker and fail-closed dispatch path, disables model-as-authorizer, uses exact-action approval, requires isolation for code execution, and authenticates local MCP endpoints.

Other candidates from the second sweep:
- **xopc (MIT):** broad local-first personal assistant, workspaces, tasks, memory and artifacts; Electron. Computer-use preview is Windows x64/macOS and requires a compatible visual model. Good product UX reference.
- **Thoth (Apache-2.0):** feature-rich local Ollama assistant with knowledge graph, 30 tools, workflow, voice, MCP and Windows/macOS installer; forked from row-bot, 0 stars and only 203 commits at inspection. Too early for foundation selection.
- **SenClaw (MIT):** Rust daemon + Flutter desktop, permissions, memory, DAG teams, scheduling, apps/MCP; only 1 star, no releases, local MLX described for Apple Silicon. Architecture reference only.
- **Nekko Agent (MIT):** Rust/TS local coding/cowork app with local model server, Ollama, context inspector, privacy shield, file recovery and MCP; coding-workspace focus, Windows unsigned, Node+Rust build prerequisites.
- **zanto (MIT):** early Tauri/Rust local workspace with Ollama, keychain, consented file/shell/web tools, SQLite and artifacts; no broad desktop control/voice/proactivity, 3 stars.

Full source-level findings and the correction that MCP bypasses LaRuche's approval broker are in [CANDIDATE_EXPANSION_AUDIT.md](CANDIDATE_EXPANSION_AUDIT.md).


## 23. Third-wave candidates — JARVIS, Operance and Touri (29 November 2026)

### JARVIS (Spidey007-Arch)
MIT, Tauri 2 + React + Rust shell + Python/FastAPI backend, Windows-only, 99 tool specs, voice, local Ollama, computer/browser control, memory, proactive agents, workflows, reminders/calendar, MCP/A2A. It has the strongest new Windows personal-assistant feature fit and a real manual report: 50 requests, 39 passed, 6 partial, 5 failed (two unconfigured connectors). It has no installer/prebuilt release; setup requires several developer prerequisites. Source audit found unguarded auto-risk primitives: type_text, press_keys, clipboard_set and web_click are not mapped to permission capabilities. web_type only escalates after private data has been read. Command classification relies on PowerShell regex. Thus JARVIS is a strong UX/product reference, not a safe foundation unchanged.

### Operance
MIT, Python 3.12+, typed deterministic desktop-action core and KDE Wayland adapter. Fedora KDE Wayland is the only release-verified target; Windows/macOS are scaffolds. It offers closed action registry, schema validation, explicit risk tiers, policy, audit and undo, and MCP calls pass through the same policy. However MCP exposes operance.confirm_pending, which directly executes the pending plan; an MCP caller can therefore confirm its own pending operation unless a human-origin confirmation proof is added. Its scope is deliberately narrow (launch/focus/windows/files/audio/network basics), not a complete personal assistant. RPM measured ~273.8 MiB. Best potential native Wayland action-layer reference, not a whole-app base; CachyOS compatibility remains unverified.

### Touri
Apache-2.0, Tauri v2/Rust/Bun/React. Persistent coding bots, existing Codex/Claude Code/OpenCode runtimes, routines, workspace approvals, optional rootless Podman/Docker bot machines, per-thread MCP tokens, human browser takeover and opt-in computer use with indicator/kill switch. Its Rust shell has useful short-lived single-use file grants that reject symlinks/oversized files and pin file identity. It is a coding-agent workspace manager, not a general Ollama-first personal assistant; no published release assets observed and platform parity needs proof. Reuse ideas for isolated coding-agent workspaces, MCP tokens and file grants.

**Updated roles:** LaRuche remains the leading lightweight Rust/Tauri whole-app candidate; Sentient and Conduit remain close alternatives. JARVIS is now a strong Windows UX reference, Operance a focused Wayland adapter reference, Touri a coding-agent isolation reference. No foundation selected.


## 24. Fourth-wave candidates — OpenClaw, Leon, Proactive Agent, Ambient

- **OpenClaw (MIT):** actively maintained gateway-centric assistant infrastructure with 20+ channels, nodes, device pairing, model/harness plugins and versioned state. Useful gateway/channel reference. Sandboxing is off by default, host tools run on host unless configured, daily update telemetry is on by default, and Linux release packages are ~402.7 MiB DEB / 475.8 MiB AppImage. Not a lightweight desktop foundation; selective gateway components only.
- **Leon 2.0:** long-running personal-assistant project with a warm, cozy, human-centered product philosophy that fits HLNA. Current develop branch is an unfinished 2.0 preview; desktop app is planned but not released. Follow for memory, skills and UX, not a foundation today.
- **Proactive Agent:** local Tauri voice assistant with persistent memory and proactive follow-ups. Installer downloads 4–8 GB of models; README minimum 16 GB RAM, recommends 32 GB and 8 GB+ VRAM. Latest inspected commit 17 Jul 2026; license not verified in inspected root files. Too heavy/unproven for target hardware and do not copy until license is verified.
- **Ambient:** Tauri/Rust + Next.js, llama.cpp/Qwen3VL-2B, Vulkan, SQLCipher, OCR, browser agent and RustPython. No root license or release assets observed; last inspected commit 16 Feb 2026; cloud worker/Supabase architecture. Exploratory only.
- **cedricziel/assistant (Rust):** small Ollama/Agent Skills/MCP runtime with persona/workspace and workers; potentially a skills/orchestration component, not a whole desktop assistant. Platform control, voice, permissions and packaging unverified.

Current architecture hypothesis to test (not a decision): HLNA-owned desktop shell + universal capability broker, with a replaceable personal-assistant runtime, OS-specific adapters, optional channel gateway and isolated specialist workspaces. Compare its integration burden against adopting one complete app.


## 25. Fifth-wave source audit — permission architecture and practical packaging

**Sentient v3:** AGPL-3.0, explicitly alpha. Strongest newly inspected approval model: one loop for chat/tasks/subagents/proactivity/voice; in-code per-tool/plugin rules; effective-risk checks; unprompted-origin policy; untrusted-content outbound reapproval; second-look checks; scoped grants. Windows installer builds from source but is unsigned; prebuilt signed downloads and macOS/Linux installers are not yet available. Critical: default sandbox backend auto uses Docker only if already running; otherwise it runs Python as the normal user in a separate process. It strips provider keys, isolates temp/home and kills process trees, but does not restrict filesystem/network/OS permissions. Docker mode is materially stronger (network none, all caps dropped, no-new-privileges, resource limits), but Docker is optional/not bundled. Getting-started recommends qwen3:8b (8 GB VRAM or 16 GB RAM) and says qwen3:4b cannot use tools; target laptop fit is unproven.

**LaRuche:** MPL-2.0, v1.7.0 (14 Sep 2026), Windows setup 13.2 MiB, Linux DEB 22.6 MiB. Best lightweight Rust/Tauri complete-assistant candidate. Source audit materially downgrades safety fit: PermissionMode::Auto allows actions; unresolved Ask becomes Allow for NiveauDanger::Safe; unknown tool registry names default Safe; auxiliary LLM judge can authorize flagged actions without human consent; unattended contexts auto-authorize unresolved calls by default unless approbation_stricte is enabled (off by default). Shell read-only classifier is string-based. MCP exposes whole tool registry and needs human-consent parity proof. Safe adoption requires replacing approval semantics, default-denying unknown tools, removing LLM authorization and making unattended no-human outcomes deny.

**Conduit:** AGPL-3.0, v1.0.0-rc.40 (26 Nov 2026), Windows setup 20.2 MiB, Linux DEB 32.7 MiB. Strong Rust-owned trust boundary; renderer does not receive provider keys or make provider calls. MCP consent is fail-closed: only explicit read-only tools auto-run; undeclared tools ask. Scheduled workflow permissions are approved as a set; widened capabilities ask again; connector side effects show exact editable arguments. Windows computer actions use typed program+argv, ask for unknown commands, taint commands after outside content, and use a write-restricted token + Job Object. Confinement is incomplete: network is throttled to near-zero, TLS/piped subprocesses/cargo may fail, and workflows can opt out. Product is a workspace, not full assistant; foundation excludes code execution, memory and skills. AGPL compliance and unsigned bundles need review. No native Wayland automation.

Ranking remains provisional: LaRuche (lightweight whole-app), Sentient (approval/task architecture), Conduit (trust boundary/workflow confinement). Compare hybrid integration cost against replacing one foundation's security core. No choice yet.


## 26. Updated optimization target — runtime performance over installer size (29 November 2026)

The user clarified that HLNA does not need a small installer or small disk footprint if runtime performance remains good. Accordingly, installer size is now a secondary convenience metric, not a major selection criterion. Do not prefer a smaller project solely because its installer is 13–20 MiB rather than several hundred MiB.

Reassess candidates primarily on measured/credible runtime costs: idle CPU/RAM, UI responsiveness, startup-to-ready, interactive action latency, local inference RAM/VRAM and tokens/sec, background indexing/memory/voice/screen-awareness overhead, gaming impact, and concurrent task behavior. Bundled runtimes and larger dependencies can be an advantage when they improve clean-install reliability without meaningful runtime overhead. Keep download size, disk footprint and update bandwidth as secondary factors.


## 27. Runtime architecture comparison — source observations, not benchmarks

A new [PERFORMANCE_AND_RUNTIME_PROFILE.md](PERFORMANCE_AND_RUNTIME_PROFILE.md) records the actual process and background-work designs found in source:
- LaRuche: Tauri shell + Rust node; two processes, system metrics every 2s, GPU query every 20s, Ollama heartbeat every 60s, periodic memory consolidation. Screen-control dependencies are compiled into the desktop-capable build, but continuous capture was not found in the inspected path.
- Sentient: Electron + frozen Python engine, with crash supervision and many async services. Voice STT/TTS are lazy unless preload is enabled; wake-word/always-listening can change idle costs.
- Conduit: Tauri/Rust app with Tokio runtime and one sleeping scheduler loop; connector subprocesses are feature-specific.
- Pan-Agent: Tauri + Go sidecar; optional/configured RAG watcher polls every 5s and performs asynchronous embedding.
- JARVIS: Tauri + Python service; local voice and document dependencies need profiling.
No fair idle-memory or latency benchmarks have been established. Do not state that any candidate is faster based on language/framework alone. Run the same Windows benchmark protocol before selection, then repeat on CachyOS. The report defines test states and measures process memory, idle CPU, startup, first-token latency, throughput, tool latency, background activity, screen-capture cost and gaming impact.


## 28. Desktop automation adapter audit — Windows and native Wayland

See [DESKTOP_AUTOMATION_ADAPTER_AUDIT.md](DESKTOP_AUTOMATION_ADAPTER_AUDIT.md). A major portability uncertainty is reduced: Windows UI Automation offers semantic access to most UI frameworks; Windows Graphics Capture offers system-selected, visibly indicated capture. KDE's XDG portal backend supports RemoteDesktop and ScreenCast, and the RemoteDesktop portal requires a system consent dialog before granting keyboard/pointer control; it can be combined with ScreenCast over PipeWire. The Rust lamco-portal crate (MIT OR Apache-2.0) wraps these interfaces and is a candidate to reuse. computer-use-rs 0.3.3 is useful for Windows/X11 semantic UI and some Wayland accessibility-tree operations, but its docs explicitly say Wayland screenshots are unavailable and synthetic input only reaches X11/XWayland apps. It cannot be the sole native Wayland backend. This suggests one HLNA-owned typed action schema/broker plus native OS adapters. No CachyOS runtime validation has been done.


## 29. Integration effort and licensing comparison

See [INTEGRATION_EFFORT_AND_LICENSE_MATRIX.md](INTEGRATION_EFFORT_AND_LICENSE_MATRIX.md). The main conclusion is to select one whole-app runtime rather than combine several full assistants. Keep LaRuche and Sentient as the two leading routes: LaRuche offers a mature Rust/Tauri personal-assistant breadth but its security core, sandbox defaults and MCP/autonomous paths need major replacement; Sentient has the strongest approval/task/untrusted-content architecture but needs real sandboxing, Linux packaging verification and runtime benchmarking. Conduit is strongest as a trust-boundary/workspace reference, but adding personal-assistant features is substantial. Pan-Agent/JARVIS are permissive-license alternatives with more security/feature work. AGPL-3.0 reuse (Sentient/Conduit) requires a distribution-license decision before copying code; LaRuche is MPL-2.0. No foundation has been selected.


## 30. Cross-platform code sandbox candidate

See [SANDBOX_RUNTIME_RESEARCH.md](SANDBOX_RUNTIME_RESEARCH.md). Arapuca v0.2.9 (Apache-2.0) is a new Rust process-sandbox candidate for both Windows and Linux: Windows AppContainer + Job Objects + restricted tokens/mitigations; Linux Landlock + seccomp + network/PID namespaces + cgroups v2. It has a Rust library and C ABI, fail-closed design, cross-platform CI and Linux adversarial integration tests. But it is a new 0.2.x project (21 stars at inspection), Windows CI is unit-level rather than end-to-end AppContainer integration, and Linux resource limits require cgroups v2 delegation. Treat as a candidate to validate, not a security guarantee. It could make Sentient/LaRuche code execution viable without requiring Docker, provided every mandatory layer is enforced. Deno and Pyodide are narrower safe scripting options. No code execution should fall back to the host.


## 19. Approval-broker and trust-boundary follow-up (29 November 2026)

New source-level audits:
- [APPROVAL_BROKER_REFERENCE_AUDIT.md](APPROVAL_BROKER_REFERENCE_AUDIT.md)
- [PLUMBQ_RUNTIME_AND_WINDOWS_PACKAGING_AUDIT.md](PLUMBQ_RUNTIME_AND_WINDOWS_PACKAGING_AUDIT.md)
- [SENTIENT_POLICY_AND_MCP_TRUST_AUDIT.md](SENTIENT_POLICY_AND_MCP_TRUST_AUDIT.md)
- [WINDOWS_FIRST_FOUNDATION_PACKAGING_COMPARISON.md](WINDOWS_FIRST_FOUNDATION_PACKAGING_COMPARISON.md)

**Sentient reassessment:** its policy design is more mature than a simple Allow/Ask/Block system. Accepted ADRs document lasting Allow/Ask/Never rules, Only-if-I-asked and Hand-it-to-me modes, read-only connection ceilings, task-scoped/time-limited grants, untrusted-content provenance, outbound/exfiltration reapproval, and a narrow MCP-only token with identity proof and a read-mostly tool whitelist. Task Ask calls pause for user approval; swarm workers and subagents without an approver refuse. These are high-value design references. The remaining concerns are AGPL-3.0-only, alpha maturity, Python/Electron packaging, distributed policy enforcement, and lack of the required native Windows UIA/WGC plus KDE Wayland adapter. Do not describe Sentient's unattended task paths as blanket approval bypasses; their secondary hold/pause mechanism must be considered.

**Plumbq reassessment:** its in-process MCP gateway, Rust-owned typed policy, exact approval request, cancellation, timeout and activity log are strong broker references. Its filesystem approval bridge is same-user writable and therefore not a secure process identity boundary. Its API-workspace-specific permission taxonomy is not a direct HLNA policy schema.

**LaRuche remains conditional:** its Rust workspace and bundled node are attractive, but the MCP handler dispatches directly to the registry and does not itself invoke the interactive permission decision. Its Ask mode also allows tools classified Safe. Any use requires an HLNA-owned broker across every execution surface.

**No foundation selected.** The new findings strengthen Sentient as a policy reference and Plumbq as a broker reference; they do not yet establish the best whole-app runtime. No source code has been copied.


## 20. Moltis and IronClaw — additional Rust candidates (29 November 2026)

See [MOLTIS_AND_IRONCLAW_FOUNDATION_AUDIT.md](MOLTIS_AND_IRONCLAW_FOUNDATION_AUDIT.md) for source-level evidence.

- **Moltis (MIT):** https://github.com/moltis-org/moltis — broad Rust personal-agent server with Ollama, memory, voice, browser, MCP, channels, scheduling and a separate GPUI desktop client. Windows release includes the server EXE but no Windows desktop client. Its documented automatic sandbox chain can fall back to Restricted Host (no filesystem isolation) or no sandbox, so fresh Windows cannot be assumed isolated without Docker. Its command approval and layered tool-name policies are useful references but not a universal exact-action capability broker. Serious runtime/feature candidate, not a drop-in Windows desktop foundation.
- **IronClaw (MIT OR Apache-2.0):** https://github.com/nearai/ironclaw — Rust assistant with Ollama, Windows MSI, WebUI, default-deny grants, exact-invocation approvals, fingerprinted capability leases, durable recovery and strict product/loop/kernel separation. Not a native desktop app. Critical current Reborn limitation: crates/lanes/ironclaw_sandbox explicitly states the Docker/CA and script execution machinery has no production constructor. Strongest new security-architecture reference; possible runtime candidate only after proof-of-fit.

**Updated stance:** HLNA's owned capability broker remains the likely security architecture. Moltis expands the whole-assistant runtime shortlist; IronClaw strengthens the kernel design reference. Neither is selected. No code copied.


## 13. Hermes Agent / Hermes Desktop

**Potential role:** Full Windows-first desktop and agent-runtime foundation.  
Repository: https://github.com/NousResearch/hermes-agent  
License: MIT.  
Inspected revision: `4b8866474cc77db7ae114af514ef0f7bf4fac236`.

Strengths:
- Native Electron + React desktop, not just a CLI wrapper; shared agent runtime with CLI and gateway.
- Bundled Windows MSIX includes Python 3.14, Node, dependencies and prebuilt interfaces; no source checkout or first-launch runtime build. Requires Windows 11 22H2+.
- Native Windows source installer also supports Windows 10 without WSL/Docker, though it is more involved.
- Local Ollama, LM Studio and llama-server support; broad browser, voice, MCP, memory, cron, messaging, skills/plugins and tool ecosystem.
- Sophisticated approval flows, explicit unattended-context handling, timeout-is-not-consent behavior, and untrusted-MCP per-tool approval.
- Security policy clearly documents the limits of its own in-process controls rather than claiming they are a sandbox.

Limitations:
- Default terminal backend executes on the host. Approval pattern scanners and in-process allowlists are explicitly not security boundaries.
- Terminal-only sandboxing does not contain Python code execution, MCP subprocesses, plugins, hooks or skills. Whole-process isolation requires Docker/Compose or NVIDIA OpenShell.
- Linux desktop artifacts are not currently published in the release matrix; Linux AppImages are diagnostic canary artifacts. CachyOS release quality is unproven.
- Large Python/Node/Electron runtime and broad dependency surface; no comparable idle-resource benchmarks yet.
- Forking the entire product may create substantial divergence/maintenance burden.

**Decision condition:** Advance Hermes to the top Windows desktop/runtime proof-of-fit alongside LaRuche. Select it only if the packaged UX/runtime materially reduces delivery effort and HLNA can replace/disable host execution, enforce a single HLNA-owned broker, and establish a real sandbox. Treat its approval engine as a UX/workflow reference, not the security kernel.

See [HERMES_AGENT_DESKTOP_FOUNDATION_AUDIT.md](HERMES_AGENT_DESKTOP_FOUNDATION_AUDIT.md) for source-level findings. No code copied; no foundation selected.

## 10. Adaptive learning and resource-fit update (30 November 2026)

A new audit compares the learning and resource architecture of Sentient v3, Thoth, Nova and Gecko. See [ADAPTIVE_LEARNING_AND_RESOURCE_ARCHITECTURE_AUDIT.md](ADAPTIVE_LEARNING_AND_RESOURCE_ARCHITECTURE_AUDIT.md).

| Candidate | New evidence | Updated role |
|---|---|---|
| Sentient v3 | Shared agent loop, one local model-job scheduler, evidence-backed user model, reviewable skill evolution, event-driven watchers; alpha, AGPL-3.0-only; verified on 8 GB VRAM / 15 GB RAM, where local tool-enabled chat is reported at 15–45 seconds and multiple engines can push inference to CPU | Strong architecture reference; do not assume full hardware fit on 4 GB VRAM |
| Thoth | Broad capability set, graph memory and Dream Cycle; Apache-2.0 license file inspected, but README release links point to a different GitHub owner so canonical provenance needs confirmation; dependency set includes LangChain/LangGraph, FAISS, sentence-transformers, Transformers and PyTorch | Feature/design reference, not a lightweight foundation until resource measurements and source provenance are verified |
| Nova | Correction-to-lesson memory loop with temporal knowledge graph; documented 20 GB+ VRAM requirement and Docker/NVIDIA stack; AGPL-3.0 | Learning design reference only; not suitable for the reference laptop |
| Gecko | Bundled 4.2 GB model and documented 8 GB+ VRAM requirement | Not suitable for the reference laptop |

Resource efficiency is now a hard decision gate rather than a secondary score. Compare idle footprint and active capability cost separately. Preserve the full feature vision through lazy activation, shared model execution, bounded concurrency, deterministic watchers, and event-triggered learning. Do not load extra models for embeddings, vision, voice, or background jobs unless the user invokes the relevant capability and the resource budget permits it.

No foundation selected; no code copied.

## 11. Lightweight Go runtime candidates (30 November 2026)

| Candidate | Evidence | Updated assessment |
|---|---|---|
| Clawlet | MIT, static Go binary, SQLite/sqlite-vec, Ollama-compatible local provider, optional semantic memory disabled by default, MCP, cron, channels; source-level security and Windows desktop fit not yet audited | **New high-priority lightweight runtime donor**; audit exec/MCP authorization and packaging before proof-of-fit |
| Picobot | MIT, project-reported ~9 MB binary/~10 MB idle RAM, Ollama-compatible provider, memory/skills/MCP/channels; public security reports flag weaknesses in command and filesystem restrictions | Lightweight architecture reference only; not a security foundation |
| PicoClaw | MIT, compact Go runtime, providers/channels/MCP/vision/model routing; upstream README warns it is early rapid development and not production-ready before v1.0 | Monitor for optimization patterns; no adoption recommendation yet |

The likely optimization opportunity is to keep the resident control plane small and move inference, browser, speech, vision, and desktop automation into bounded on-demand workers. The assistant's full feature set need not imply that all expensive subsystems are continuously resident. See the expanded adaptive/resource audit for source revisions and limitations.

## 12. Row-Bot (formerly Thoth) adaptive-learning update (30 November 2026)

The canonical Thoth successor is [siddsachar/row-bot](https://github.com/siddsachar/row-bot), not the earlier `tokwalabs/Thoth` snapshot. The official README identifies Row-Bot as formerly Thoth. Its license is Apache-2.0.

Row-Bot is now the strongest adaptive-learning reference in the research: it captures corrections/stops/retries/failed steps, diagnoses a bounded set of issues during quiet hours, drafts lessons/ways of working/skill diffs, tests proposed changes on held-out work, uses monthly token budgets, defaults to human review, supports undo, and structurally prevents learning from changing approvals/tools/permissions/spending. Its learning subsystem is substantially more rigorous than unconstrained self-rewriting.

It is not yet a selected foundation. Its README reports roughly 430 MB Windows and 820 MB Linux downloads, and its Python dependency set is extensive (LangChain/LangGraph, FAISS, sentence-transformers, PyTorch-related packages, browser, voice, document/media libraries). Idle RAM and 4 GB VRAM fit remain unmeasured; Linux is browser-first and native Computer Use is listed for Windows/macOS, not Linux. Treat it as a top-tier learning/design reference and conditional whole-app candidate, pending a real resource and CachyOS fit audit.

See [ADAPTIVE_LEARNING_AND_RESOURCE_ARCHITECTURE_AUDIT.md](ADAPTIVE_LEARNING_AND_RESOURCE_ARCHITECTURE_AUDIT.md) for exact source revision and implementation details.


## Final recommendation — 30 November 2026

The source, license, security, adaptive-learning and Windows packaging review is consolidated in [FINAL_FOUNDATION_AND_IMPLEMENTATION_BLUEPRINT.md](FINAL_FOUNDATION_AND_IMPLEMENTATION_BLUEPRINT.md).

- Preferred candidate: Row-Bot v5.4.0, Apache-2.0, pinned commit 29f38e47f76e41ba86e866b5d91454f4fd4899c1.
- Fallback: LaRuche v1.7.0, MPL-2.0; older release and materially more approval/security replacement work.
- No whole-app merge or custom shell is recommended unless a measured limitation requires it.
- Mandatory Row-Bot changes: remove install stats, do not ship CUA Driver, replace desktop automation, build the universal broker and fail-closed OS sandbox, lazy-load background capabilities, and add WebView2 provisioning to Windows packaging.
- Remaining user decisions: foundation approval and HLNA distribution license. Source import is blocked until both are explicit.
