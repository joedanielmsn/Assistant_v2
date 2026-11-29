# HLNA — Execution Roadmap and Exit Criteria

**Repository:** `joedanielmsn/Assistant_v2` is the single complete HLNA repository. Every plan, source component, integration, build, installer, test, release and future update stays here. No separate application repository.

## Stage 0 — Consolidate the product baseline
**Work:** Keep the master plan, source-reuse register, architecture decisions, security requirements, platform plan and research aligned with the user's latest direction.  
**Exit:** One authoritative product direction; no stale repo split or conflicting platform priority.

## Stage 1 — Finish foundation and license selection
**Work:** Complete source-level comparison of Row-Bot, LaRuche, Sentient and Athen as whole-assistant candidates, with PicoClaw as a possible lightweight Go agent backend and Conduit/Plumbq as trust-boundary references. Compare Pan-Agent/JARVIS and focused adapters selectively. Inspect all invocation paths, approvals, sandboxing, Windows-first packaging, local-model/runtime bundling, Ollama tool calling on target hardware, idle/active resource profiles, maintenance burden, and exact licenses. Compare Qwen3.5-2B, Toolcall-2B and BotPsy-0.8B on the same target hardware; BotPsy is restricted to synthetic/non-sensitive evaluation because its model card excludes personal and sensitive information.  
**Exit:** One evidence-backed foundation recommendation with pinned source revision, integration boundaries, replacement plan, license implications and known gaps. Present the major decision to the user before integrating a foundation.

## Stage 2 — Focused Windows proof of fit
**Work:** On Windows, build the smallest proof using the selected upstream foundation: launch, connect Ollama, complete a chat, run one harmless read-only tool, prove broker-mediated exact approval, prove denial, cancel an operation, persist/reopen a session, and produce a development build. Validate 32K Agent Mode and model tool quality, and compare the selected Qwen/Toolcall/BotPsy route without running models concurrently. Reuse upstream tests; avoid broad test cycles.  
**Exit:** Highest-risk assumptions are proven and the integration route is viable. Do not expand scope during this stage.

## Stage 3 — Monorepo application foundation
**Work:** Establish the app directory structure inside this repository; pin upstream source/submodules or vendored components; add HLNA identity, app lifecycle, local data paths, provider abstraction, settings, process supervision, error handling and update strategy.  
**Exit:** A branded, launchable Windows HLNA app exists from this repository with reproducible build instructions.

## Stage 4 — Security and capability broker
**Work:** Implement the HLNA-owned default-deny broker, exact-action grants, permission center, activity journal, tool provenance, authenticated local IPC, secret handling and fail-closed behavior. Route chat, MCP, integrations, agents, tasks, schedules and desktop actions through it.  
**Exit:** No supported execution route can bypass policy; denied or unavailable authorization never becomes implicit consent.

## Stage 5 — Core assistant experience
**Work:** Chat, Ollama-first model setup, optional llama.cpp-compatible provider, conversation persistence, memory controls, skills, task/missions, bounded specialist delegation and recovery.  
**Exit:** Reliable local-first assistant with visible, recoverable work and no permission escalation.

## Stage 6 — Tools, browser and computer use
**Work:** Add one selected browser engine; implement typed action contracts and Windows UI Automation/Windows Graphics Capture adapters. Keep screen awareness off by default and separate from computer control.  
**Exit:** Supported Windows actions work with clear consent, target constraints and stop controls.

## Stage 7 — Optional voice and screen context
**Work:** Add optional push-to-talk voice and independently evaluated screen context.  
**Exit:** Features are optional, lazy-loaded, visible, pausable and disabled cleanly.

## Stage 8 — CachyOS/Linux port and native Wayland
**Work:** Add CachyOS/Linux build and packaging; implement KDE Wayland XDG Desktop Portal/RemoteDesktop/ScreenCast adapters. Validate fresh install, permissions, process sandbox prerequisites and performance when CachyOS is accessible.  
**Exit:** Linux users can install and use the supported feature set without manually installing developer prerequisites.

## Stage 9 — Installers and release hardening
**Work:** Produce Windows and CachyOS installers; bundle/provision runtime dependencies; validate fresh install, upgrade, uninstall, data retention, recovery, signing/provenance and release artifacts.  
**Exit:** Non-developers can install on a fresh supported OS.

## Stage 10 — Refinement and ongoing maintenance
**Work:** Design, accessibility, responsiveness, idle-resource use, gaming impact, provider quality, upstream security updates and evidence-based component replacement.  
**Exit:** Agreed product requirements are met and the maintenance process is repeatable.

## User-effort constraints
- Assistant should do most research, planning and implementation.
- Use VS Code and a guided workflow.
- Prefer free development tools and services.
- Minimize progress pings; report at major decisions or completed deliverables.
- Consolidate any required terminal actions into one understandable batch.
- Avoid repeated manual testing when upstream automation and focused integration checks can establish confidence.
- App/installer size is secondary to runtime performance.
