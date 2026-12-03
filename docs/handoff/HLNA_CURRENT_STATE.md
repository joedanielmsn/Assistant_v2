# HLNA current engineering state

**Updated:** 3 December 2026
**Repository:** `joedanielmsn/Assistant_v2`
**Integration branch:** `integration/row-bot-v5.4.0`
**Latest merged feature:** PR [#6](https://github.com/joedanielmsn/Assistant_v2/pull/6), merge commit `62bf4aa`

## Verified state

- The user confirmed the updated Windows build works, including the Calculation skill flow. Earlier user confirmation covered sending a message, receiving a response and retaining conversations after restart.
- The tool-call loop is implemented in HLNA-owned Python. Only `calculator_evaluate` is exposed; calls are bounded to three rounds and four calls per response and dispatched through `CapabilityBroker`.
- The desktop has an opt-in Calculation skill from a versioned built-in catalog. It is static guidance, has visible provenance and a fixed supported tool ID, and does not add handlers or bypass policy.
- Unknown skill IDs fail before a worker starts or a user message is persisted. Unknown model tool names are not executed.
- The overlay shares the same core but currently does not offer skill selection. Microphone and screen capture remain off.
- PR #6 merged to `integration/row-bot-v5.4.0`. Both CI workflows passed: `Python and Rust unit tests` and `Tauri desktop host validation`.
- Local validation before merge: 106 Python unit tests, 10 Rust process-bridge tests, 5 Tauri command-surface tests and the Vite UI build passed. A host-level live test with the Calculation skill returned `437` and recorded one allowed calculator audit event.

## Recent commits

- `98067aa` — fixed blank Ollama responses and model thinking.
- `ffd90e3` — added brokered Ollama tool calls.
- `c5c401f` — added the opt-in first-party Calculation skill.
- `62bf4aa` — merged PR #6 into integration.

## Immediate next work

The next work is the reuse-first foundation comparison documented in [REUSE_FIRST_FOUNDATION_AND_SOURCE_ADOPTION_AUDIT_2026-12-03.md](../research/foundations/REUSE_FIRST_FOUNDATION_AND_SOURCE_ADOPTION_AUDIT_2026-12-03.md). Compare Hermes Agent + Desktop and Row-Bot v5.4.0 before implementing another HLNA-owned capability. The proposed system-information skill is paused until the foundation decision. Keep this user-verified Windows build intact while evaluating alternatives.

## Local worktree caution

The following local state was intentionally left uncommitted and must not be deleted or swept into another change without inspecting it:

- `desktop/app/Cargo.toml` has a local edit and `desktop/app/resources/python/.gitkeep` is deleted.
- `desktop/app/Cargo.lock` and `desktop/host/Cargo.lock` are untracked.
- `desktop/app/resources/python/` contains the staged CPython payload, generated runtime archive and manifest. The local NSIS/MSI installers were built from this payload.

The PowerShell runtime packager is subject to the machine's script execution policy. Do not weaken or bypass that policy. If packaging validation is needed, use an approved method and verify the resulting staged runtime through the existing Rust bridge test.


## Live repository state — 3 December 2026

- Canonical `main`: `078cd91777200374f7cdfc198e1df3938fe9e21b`.
- `integration/row-bot-v5.4.0`: `62bf4aa37f7af8f92963a9d5d8f0478ed5a99082`, two commits behind `main`.
- PR #5 remains open against the older integration branch. Its handoff additions overlap later documentation on `main`; inspect and reconcile before merge or closure.
- The current source-adoption audit is research-only. No application source was replaced or removed.
