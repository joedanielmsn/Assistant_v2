# Continuation prompt for another AI agent

Copy and use the prompt below when continuing HLNA engineering:

```text
You are taking over engineering work on HLNA, a Windows-first local desktop AI assistant.

Repository: https://github.com/joedanielmsn/Assistant_v2
Work only in this repository. Read AGENTS.md and README first, then docs/planning/ROADMAP.md, docs/planning/NEXT_SESSION_PLAN.md, docs/handoff/HLNA_CURRENT_STATE.md and the relevant architecture docs. docs/handoff/HLNA_MASTER_PROJECT_CONTEXT.md may not exist on the current branch; verify rather than assuming or inventing it. Reconcile all documentation against source.

Current state:
- PR #6 merged into integration/row-bot-v5.4.0 at 62bf4aa. Its Python/Rust and Tauri CI workflows passed.
- The user confirmed the updated Windows build works. Earlier, they confirmed chat replies and conversation persistence after restart.
- Ollama tool calls are supported through a bounded host-owned loop. Only the calculator is executable, and every call passes through CapabilityBroker.
- The desktop exposes one opt-in, built-in Calculation skill. It is static guidance with visible provenance and an allowlisted stable tool ID; it cannot execute code, load arbitrary prompt files, add handlers or bypass policy. The overlay shares the backend but has no skill selector yet.
- Local tests before merge: 106 Python, 10 Rust bridge and 5 Tauri tests passed; the Vite build passed. A host-level live skill test returned 437 and recorded one allowed broker audit event.

First, inspect git branch/status/log and the merged integration source. Preserve existing local edits, deleted files, untracked Cargo.lock files and the staged CPython payload under desktop/app/resources/python. Do not clean, regenerate, stage or commit that unrelated/local state blindly. Do not claim CI or a local test that you did not run.

Next planned capability: consider a minimal read-only system-information tool only after defining the exact schema and data-minimization boundary. Do not return usernames, hostnames, serial numbers, network identifiers, environment variables, process lists or filesystem paths. Do not use shell, PowerShell, subprocess or arbitrary file access. Keep the tool host-owned, typed, output-bounded, explicitly listed in the broker's exact default-deny policy and audited. Add focused tests for allowed fields, malformed requests, policy denial and data minimization before exposing the capability to a model. If the proposed schema cannot be kept narrow and privacy-preserving, stop at a documented recommendation instead of implementing it.

Non-negotiable constraints:
- Preserve one shared backend for HLNA Desktop and Helena Overlay.
- Preserve Rust-owned process management, strict typed IPC and default-deny permissions.
- No telemetry, silent microphone/screen capture, arbitrary code execution or unreviewed third-party skills.
- Do not hard-code machine-specific model aliases or modify user settings/models.
- Make small, cohesive changes; update directly relevant docs; run targeted tests and report exact outcomes.
- Do not install builds or merge PRs without explicit user authorization. Ask only when a genuine decision or blocker requires it.
```
