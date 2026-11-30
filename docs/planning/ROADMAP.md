# HLNA — Execution Roadmap and Exit Criteria

**Repository:** `joedanielmsn/Assistant_v2` is the single complete HLNA repository. Every plan, source component, integration, build, installer, test, release and future update stays here.

## Stage 0 — Product baseline and repository consolidation
**Status: COMPLETE.** The master plan, architecture, source reuse register, security requirements, platform plan and research are consolidated in one repository. Windows is the current platform; CachyOS/Linux remains a required future target.

## Stage 1 — Foundation direction and static source review
**Status: USER-APPROVED DIRECTION; STATIC REVIEW COMPLETE.** Row-Bot v5.4.0 at `29f38e47f76e41ba86e866b5d91454f4fd4899c1` is the approved foundation direction, subject to proof-of-fit, licensing and privacy/security gates. LaRuche v1.7.0 is fallback. The exact Row-Bot source remains pinned as an audit-only submodule; no application source has been imported.

Completed: whole-app comparison, source/startup/resource static reviews, release LICENSE/NOTICE check, initial telemetry/CUA findings, Windows packaging workflow and payload-manifest inspection.

Open: complete Python/native/frontend/assets/models licensing; prove Windows baseline; remove install-count telemetry; replace CUA Driver; prove permission-broker enforcement; measure real runtime behavior.

## Stage 2 — Windows proof of fit and compliance gates
**Status: ACTIVE; tooling improved, Windows checks NOT YET EXECUTED.**

Work:
- Complete exact Windows installer/payload and WebView2 investigation. The Windows preflight now statically includes WebView2, Python PATH and Tcl/Tk checks; run it on the actual Windows host.
- A recursive pinned Git-tree inventory is recorded: static assets 33.0 MB; buddy packs 25.8 MB; fonts 86 WOFF2 files / 25 families / 3.06 MB; sounds, skills, tool guides and docs content are separately counted. Generate the actual staged-payload SHA-256 manifest next.
- Reconcile all 306 pinned Python packages, frontend and nested Node locks, native libraries, fonts/icons/sounds/skills/docs and model/data assets. The scoped scanner is improved but has not yet been run against target environments.
- Select a minimal core runtime profile rather than shipping all extras by default.
- Prepare privacy/security patches and the HLNA-owned Windows automation adapter.
- Run one compact Windows source build/launch/chat/persistence/approval smoke with local Ollama and outbound-network observation.
- Capture idle/startup/active resource baseline.

Exit: mandatory license and security gates have evidence; app runs on Windows with the required core workflow; no product telemetry; permissions fail closed; runtime/resource measurements recorded.

## Stage 3 — Controlled source adoption
**Status: BLOCKED ON STAGE 2 EXIT.**

Import the reviewed immutable upstream commit as a Git subtree under one canonical path. Preserve upstream history where practical, retain exact LICENSE/NOTICE and third-party notices, generate provenance and SBOM, and record every modified/removed/replaced upstream path. See [ROW_BOT_SOURCE_ADOPTION_RUNBOOK.md](../research/foundations/ROW_BOT_SOURCE_ADOPTION_RUNBOOK.md).

## Stage 4 — HLNA identity, lifecycle and data ownership
Apply product identity, user data paths, local-first defaults, provider abstraction, lifecycle supervision, recovery and update strategy. Exit: reproducible HLNA Windows development build.

## Stage 5 — Security and capability broker
Implement the default-deny broker, exact-action grants, permission center, activity journal, tool provenance, authenticated IPC, secret handling and fail-closed behavior. Ensure chat, MCP, plugins, agents, tasks, schedules and desktop actions cannot bypass policy.

## Stage 6 — Core assistant experience
Integrate local chat, Ollama-first model setup, optional OpenAI-compatible/local backends, persistence, memory controls, skills, tasks/missions, bounded delegation and recovery.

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
