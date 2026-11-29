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
- Goose Desktop is the leading whole-app candidate to validate; Goose/oi-kit is the Rust-native route for an HLNA-owned Tauri shell. Pan-Agent is now a source for Tauri/React patterns and Windows-native automation tools, not a ready-made desktop agent; Interpreter Workstation remains a permission/runtime reference because of its very large installer. No foundation has been selected.
- Open Interpreter informs durable workspace execution; Nod informs security architecture; Personal Jarvis informs features and workflows.
- HLNA owns identity, permissions, data ownership, provider abstraction, and user experience.
- Local-first, Ollama by default, cloud opt-in, no telemetry.
- Linux/CachyOS first, Windows supported.
- Screen awareness is optional and off by default; Screenpipe is not a required dependency.

**Important:** The foundation has not yet been selected and no candidate code is claimed to be integrated. The next step is a focused Windows proof comparing Goose Desktop against oi-kit in a Tauri shell, including the possibility of reusing Pan-Agent's Windows automation tools through MCP.

See [HLNA_MASTER_PLAN.md](HLNA_MASTER_PLAN.md) for the authoritative product plan.


## Current work — 29 November 2026

Stage 1 source audit has narrowed the decision. See [Initial Source Audit](INITIAL_SOURCE_AUDIT.md) and [Foundation Comparison](FOUNDATION_COMPARISON.md) for the latest findings. The next step is a narrow Windows proof-of-fit, not a full implementation.
