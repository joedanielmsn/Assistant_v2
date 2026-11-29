# Assistant_v2 — HLNA v3 Planning Workspace

This repository is the planning and architecture workspace for **HLNA v3**. It is intentionally separate from the product implementation repository.

## Start here

1. [HLNA Master Plan](HLNA_MASTER_PLAN.md) — product vision, architecture, principles, and execution sequence.
2. [Foundation Comparison](FOUNDATION_COMPARISON.md) — Pan-Agent, Goose/oi-kit, Open Interpreter, Nod, Personal Jarvis, and other candidates.
3. [Security and Permissions](SECURITY_AND_PERMISSIONS.md) — trust boundaries, capabilities, approvals, and audit requirements.
4. [Missions, Memory, and Skills](MISSIONS_MEMORY_AND_SKILLS.md) — long-running work, specialist agents, knowledge, and routines.
5. [Resource and Platform Plan](RESOURCE_AND_PLATFORM_PLAN.md) — Linux/Wayland, Windows, modest hardware, voice, screen awareness, and installers.
6. [Source Reuse Register](SOURCE_REUSE_REGISTER.md) — provenance, licenses, exact paths, and integration method.
7. [Architecture Decision Log](ARCHITECTURE_DECISIONS.md) — accepted decisions and open choices.
8. [Execution Roadmap](ROADMAP.md) — stages and exit criteria.

## Current direction

- Reuse-first: start from mature software; do not rebuild working subsystems without a strong reason.
- Pan-Agent and Interpreter Workstation are whole-app finalists; Goose/oi-kit is the leading embeddable runtime candidate. No foundation has been selected.
- Open Interpreter informs durable workspace execution; Nod informs security architecture; Personal Jarvis informs features and workflows.
- HLNA owns identity, permissions, data ownership, provider abstraction, and user experience.
- Local-first, Ollama by default, cloud opt-in, no telemetry.
- Linux/CachyOS first, Windows supported.
- Screen awareness is optional and off by default; Screenpipe is not a required dependency.

**Important:** The foundation has not yet been selected and no candidate code is claimed to be integrated. The next step is source-level and license validation, followed by a small proof-of-fit.

See [HLNA_MASTER_PLAN.md](HLNA_MASTER_PLAN.md) for the authoritative product plan.


## Current work — 29 November 2026

Stage 1 source audit has begun. See [Initial Source Audit](INITIAL_SOURCE_AUDIT.md) for the first evidence-backed findings and revised shortlist. The next step is a narrow proof-of-fit, not a full implementation.
