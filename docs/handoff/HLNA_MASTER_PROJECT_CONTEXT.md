# HLNA — Master Project Context

**Last consolidated:** 3 December 2026  
**Canonical repository:** https://github.com/joedanielmsn/Assistant_v2  
**Active development branch at handoff:** `integration/row-bot-v5.4.0`  
**Handoff branch:** `docs/complete-hlna-handoff`

This document consolidates product intent, user decisions, architecture, implementation history, environment facts and evidence available from the project records and recent working sessions. It is a handoff aid, not a substitute for inspecting the current source tree and Git history.

## 1. Product goal and identity

HLNA is a polished, warm, calm, natural desktop AI companion inspired by the name Helena / ARK. It must not feel robotic, stiff, terse, pushy, overexcited or like a generic “Jarvis” clone.

Product priorities, in order:
1. Reliable, usable end-to-end desktop assistant.
2. Local-first operation, privacy and explicit user control.
3. Feature-rich capability without unnecessary resource overhead.
4. Fast, responsive interaction and predictable recovery.
5. Modular extensibility without compromising the core.
6. Windows first; CachyOS/Linux remains a future target.

The user is open to changing existing ideas, architecture and technologies when evidence supports a better product. Prefer mature, maintained components and justified reuse over unnecessary custom implementation. Do not make architecture decisions solely to preserve an old plan.

The user wants autonomous, batched engineering work, short meaningful summaries, and only important decisions/validation requests. Avoid frequent small progress reports and repetitive one-command-at-a-time requests.

## 2. Repository and source-of-truth rules

- All HLNA planning, research, architecture, source, integrations, tests, packaging, assets and release work belongs in this repository only.
- Do not create or move HLNA work into another repository.
- Preserve existing folder organization and conventions after inspecting the live tree.
- Do not force-push, rewrite history, or commit directly to `main` for ordinary implementation.
- Use cohesive feature/fix branches and pull requests.
- Keep `main` and `integration/row-bot-v5.4.0` synchronized according to the repository's documented workflow; verify actual branch heads before assuming they match.
- The Row-Bot source is pinned as an audit-only submodule at commit `29f38e47f76e41ba86e866b5d91454f4fd4899c1`. No upstream application source should be imported until proof-of-fit, licensing, privacy and security gates are evidenced.
- Row-Bot v5.4.0 is the approved foundation direction conditionally; LaRuche v1.7.0 is the fallback if a blocking issue is found. Re-evaluate if current evidence warrants it.
- Earlier HLNA_v1 and HLNA_v2 repositories are historical references only. Do not resume development there.

## 3. User environment

Current active development environment:
- Windows only at present. CachyOS/Linux access is unavailable and Linux validation is deferred.
- Local clone path: `C:\Users\Daniel\Projects\Assistant_v2`.
- Windows preflight previously passed for Git 2.56.1, Node v24.15.0, npm 11.12.1, Python 3.13.2, uv 0.13.8 and WebView2 Evergreen 157.0.4341.60.
- PowerShell execution policy blocked the `npm.ps1` shim; use `npm.cmd` rather than weakening policy.
- Python 3.15.2 was earlier first on PATH; Python 3.13.2 was explicitly selected for preflight using PATH adjustment. Avoid relying on an ambiguous global Python.
- User hardware previously reported: ASUS TUF A15, Ryzen 7 170 (8C/16T), NVIDIA RTX 3050 Laptop GPU with 4 GB VRAM, Radeon 680M iGPU and 16 GB RAM. Confirm before relying on this as current hardware.
- User intends to dedicate GPU resources to the stronger AI profile when actively using HLNA and use a weaker profile while gaming. Do not assume game detection or automatic switching exists unless implemented and tested.

## 4. Product architecture and user-approved direction

### Desktop surfaces

HLNA has two separate desktop surfaces backed by one shared assistant core:

1. **HLNA Desktop** — full chat/workspace application.
2. **Helena Overlay** — compact, movable, resizable, independently show/hide, always-on-top companion.

Both surfaces must share one:
- Rust-owned host and backend process boundary.
- Sidecar/runtime instance.
- Model/provider supervisor and active model sessions.
- Conversation and message store.
- Memory, tools, skills, tasks and activity state.
- Settings, privacy choices and permission broker.

Closing or hiding one surface must not terminate the other. Explicit app-wide quit is separate.

### Visual direction

Approved direction:
- Semi-transparent liquid-glass surfaces.
- Dark atmospheric/cosmic background.
- ARK-inspired metallic neon accents: cyan/teal primary, restrained violet, electric blue and amber.
- Readability and restrained glow take priority over excessive blur/transparency.
- Helena's intended holographic “The One Who Waits” appearance; do not substitute an unrelated generic avatar and claim fidelity.
- Overlay compact and unobtrusive by default.

Overlay states should accurately distinguish idle, thinking/working, speaking, listening (only when explicitly enabled), paused/muted and offline/error. Microphone and screen awareness are separate opt-ins, off by default, and must have unmistakable active indicators. Include reduced-motion, high-contrast and reduced-transparency modes.

### Technical direction currently implemented

- Tauri v2 desktop host, Rust-owned lifecycle and process management.
- React + TypeScript frontend.
- Python sidecar using bounded JSONL IPC.
- Ollama loopback integration as the local-first model backend.
- SQLite-backed conversation persistence.
- Shared SidecarClient and bounded stream/cancellation lifecycle.
- Default-deny capability broker and append-only audit sink.
- Typed, versioned IPC command allowlist.
- Host-owned model profiles and persistent per-profile model assignments.
- No WebView shell/process execution or arbitrary executable path input.
- No telemetry/analytics; no silent capture or background model downloads.

Treat this as the current direction, not an excuse to retain a component if a source review proves it unsuitable.

## 5. Security, privacy and reliability requirements

- Local-first by default; outbound network access must be explicit and documented.
- No telemetry, analytics or install-count tracking in the shipped product.
- Permissions are default-deny and granted for specific actions, not broad hidden capabilities.
- All tools, browser/computer use, MCP, plugins, agents, tasks and scheduled actions must pass through the same capability broker.
- Tauri caller identity is derived from trusted host context, not frontend-supplied labels.
- Overlay has a narrower capability set than desktop.
- Never expose arbitrary shell/process execution or arbitrary filesystem access to a WebView.
- Sidecar executable path and arguments are fixed by trusted host configuration, never supplied by frontend input.
- Validate inputs, bound message sizes/queues/timeouts, handle malformed protocol frames, cancel cooperatively and reap child processes.
- A backend crash must be visible in both surfaces; do not silently spawn duplicate runtimes or switch to an unapproved backend.
- Do not claim microphone, screen, memory, model, context-window or tool capabilities unless the host actually reports them.
- Do not claim local Windows validation based only on GitHub Actions CI.

## 6. Model profile and benchmark findings

Model names below are the user's local Ollama setup and must not be hard-coded as universal defaults in the repository.

Installed/tested at the last recorded local session:
- `qwen3.5:0.8b`
- `qwen3.5:2b-q4_K_M`
- `qwen3.5:4b-q4_K_M`
- Local alias `hlna-2b-gpu` based on `qwen3.5:2b-q4_K_M`, Modelfile context set to 8192.

Measured with capped 256-token outputs:
- 2B alias: approximately 96–97 tokens/sec; fully GPU-resident; reported model/VRAM allocation around 1.67 GB.
- 4B: approximately 8 tokens/sec; reported model bytes around 4.66 GB and VRAM allocation around 1.89 GB, partial GPU offload.
- 0.8B: approximately 125–131 tokens/sec; reported allocation around 844 MB.

A 2B near-capacity retrieval check used an approximately 31,177-token prompt with 32,768 context and recovered exact beginning/end markers and a note count of 600. It generated 180 tokens at approximately 77.3 tokens/sec with thinking disabled. Prompt-cache effects may have affected processing time; this was not a rigorous uncached throughput benchmark.

Working profile candidates:
- Focused: 32K context, assigned to a stronger installed model.
- Gaming: 16K context, assigned to a smaller installed model.
- Profiles should use user-selected installed model identifiers, never universal hard-coded aliases.
- The host validates inference options and blocks profile/model assignment changes during active streams.
- Do not infer that context allocation proves full-context quality, total GPU use, or total system memory.
- No further model benchmarking is currently requested; user explicitly asked to move on from model testing.

## 7. Implementation history and verified evidence

### Foundation/backend
Repository work has included:
- Default-deny capability broker and append-only audit sink.
- Loopback-only Ollama adapter, SQLite persistence and chat orchestration.
- Bounded background chat, cooperative cancellation and safe deferred shutdown.
- Persistent non-secret host settings with schema migration and atomic writes.
- Strict versioned IPC router and bounded stream registry.
- Python sidecar readiness handshake, bounded JSONL framing, malformed-input recovery and EOF cleanup.
- Rust process bridge with fixed-argument child launch, bounded stdout reader, handshake/request-ID validation, timeout fail-closed behavior and graceful/forced shutdown.
- Grounded HLNA identity/model disclosure policy injected into provider turns.
- Host-owned Focused/Gaming profile layer and persistent per-profile model assignments.
- Desktop model profile controls and a separate overlay interaction surface.

### CI evidence recorded in repository
- Python unit suite 72/72 and Rust process bridge integration suite 8/8 were recorded as passing on Windows and Linux in workflow run 47047786616.
- Tauri host workflow 47050468573 passed frontend dependency install, static UI build, host policy tests and Tauri cargo check on windows-latest and ubuntu-24.04.
- Windows CPython runtime staging and Rust-to-packaged-Python conversation create/list/shutdown integration passed in recorded CI.
- Corrected CI runtime measurements: payload 24,553,108 bytes (~23.4 MiB), cold start 438.43 ms, idle working set 27,807,744 bytes (~26.5 MiB). These are CI samples, not user-machine guarantees.
- Runtime DLL inventory recorded: `vcruntime140.dll`, `vcruntime140_1.dll`. Clean-machine Universal CRT and WebView2 behavior remained release checks.
- Later PR #2 and #3 introduced host-owned model profiles/lifecycle and interactive Helena Overlay; PR #4 corrected the Windows bundled Python resource path. See GitHub PR history and inspect merged source for exact current details.

### Windows packaging/runtime
- Pinned CPython 3.14.10 x64 embeddable runtime is staged by `scripts/package_windows_python_runtime.ps1` with official archive SHA-256 verification, strict file allowlist, provenance/licence manifest and restricted `._pth` search path.
- Tauri bundles `desktop/app/resources/python/`.
- The app must resolve Python under the packaged Tauri resources path, not system Python/PATH.
- A path bug was fixed: host path changed from an incorrect `resources`-less path to the actual resource layout. Merged PR #4: https://github.com/joedanielmsn/Assistant_v2/pull/4
- PR #2: https://github.com/joedanielmsn/Assistant_v2/pull/2
- PR #3: https://github.com/joedanielmsn/Assistant_v2/pull/3

### Installer artifact
A replacement Windows installer artifact was recorded from workflow run `47115315840`, artifact ID `15726126943`, name `hlna-windows-installers`, size ~27.8 MB:
https://github.com/joedanielmsn/Assistant_v2/actions/runs/47115315840/artifacts/15726126943

It contains NSIS and MSI installers. The recommended installer filename is `HLNA_0.1.0_x64-setup.exe` (NSIS). GitHub artifact download requires repository access/login.

**Critical local-validation status:** The user previously reported that HLNA's backend was offline and the app was unusable. A replacement installer was built after fixing the resource path and the user was asked to install it over the old version and verify the packaged Python path. There is no confirmed user result yet in the available project record. Do not claim the replacement works until the user confirms. Prior diagnostic showed the bundled Python executable existed at:
`%LOCALAPPDATA%\HLNA\resources\python\python.exe`
and reported Python 3.14.10. The earlier app looked for the wrong path:
`%LOCALAPPDATA%\HLNA\python\python.exe`.

The user's previous Ollama `/api/tags` endpoint was responding and listed the models above. That does not prove the HLNA sidecar or chat route is healthy.

## 8. Licensing and upstream audit

- Row-Bot is pinned audit-only; no application source imported yet.
- An earlier lockfile-only scan produced 2,596 package records across seven scopes:
  - desktop frontend 414
  - documentation site 1,289
  - optional learning engine 152
  - optional WhatsApp bridge 117
  - install-count service 159
  - Railway relay 159
  - upstream desktop runtime 306
- Preliminary status counts: 2,062 declared licences needing verification, 73 human-review-required, 458 not reconciled to an installed environment, 3 unknown.
- Unknown metadata records: documentation-site packages `eval 0.1.8`, `format 0.2.2`, `require-like 0.1.2`.
- This was a lockfile metadata inventory only, not licence clearance. Installed environments and actual package/native-library/font/icon/sound/model licence files were not all inspected.
- User earlier said Apache licensing was “good enough” as a preference, but that does not establish that all upstream or bundled dependencies are Apache-licensed or cleared.
- Complete licence, attribution, notice, model-weight and native binary reviews before release or upstream source adoption.

## 9. Roadmap and delivery order

The repository roadmap includes these broad stages:
1. Repository/product baseline — completed.
2. Foundation source review, Windows proof-of-fit and compliance — active/incomplete.
3. Controlled upstream source adoption — blocked on proof and compliance gates.
4. HLNA identity, lifecycle and data ownership.
5. Security/capability broker.
6. Core assistant experience.
7. Browser/tools/computer use.
8. Optional voice, learning and screen context.
9. CachyOS/Linux and native Wayland.
10. Installers and release hardening.
11. Refinement and maintenance.

The live implementation has progressed beyond some older roadmap wording. In particular, do not rely on stale statements saying the Tauri host or overlay does not exist. Inspect the current source, CI and PRs. The immediate priority has shifted to getting a working installed Windows chat experience, not adding more optional features.

## 10. Immediate priorities and known unknowns

1. Establish whether the user installed the replacement NSIS installer and capture the exact current app/backend error.
2. Reproduce and fix the backend-offline condition end-to-end: Tauri resource resolution → packaged Python startup → sidecar ready handshake → Rust SidecarClient request/response → Ollama status → chat stream → persistence.
3. Inspect packaged app logs and source paths. Do not assume the previous path fix fully resolves all startup issues.
4. Add regression tests for the exact failure and run Windows CI.
5. Provide one grouped PowerShell validation batch only after the fix is ready.
6. Confirm actual local Windows launch/chat/persistence with user-provided output.
7. Only then resume additional feature work and broader licensing/source-adoption gates.

## 11. Working rules for the next agent

- Start by reading `AGENTS.md`, repository README if present, `docs/planning/ROADMAP.md`, `docs/planning/NEXT_SESSION_PLAN.md`, this document and the current architecture docs.
- Inspect the current branch, commit history, uncommitted state (if local access), all open PRs and CI before editing.
- Reconcile this handoff against current source. Correct stale statements with evidence; do not blindly trust this document.
- Work in cohesive batches, not speculative broad rewrites.
- Keep a running decision log and update roadmap/session handoff as implementation changes.
- Run focused tests first, then relevant full CI. Distinguish CI from local Windows verification.
- Never report a feature as complete based only on planned design or a passing compile.
- Avoid machine-specific model aliases and secrets in committed files.
- Preserve privacy, fail-closed permissions and user data.
