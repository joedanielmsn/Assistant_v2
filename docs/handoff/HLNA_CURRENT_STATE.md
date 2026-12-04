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

Follow `docs/planning/NEXT_SESSION_PLAN.md`. The next capability candidate is a minimal, read-only system-information tool, but design its data schema and privacy boundary before implementation. Exclude identifiers, process lists, environment variables and paths; do not use shell, PowerShell, subprocess or arbitrary file reads. Keep permissions exact and default-deny, with typed inputs/outputs, bounded output and audit tests.

## Local worktree caution

The following local state was intentionally left uncommitted and must not be deleted or swept into another change without inspecting it:

- `desktop/app/Cargo.toml` has a local edit and `desktop/app/resources/python/.gitkeep` is deleted.
- `desktop/app/Cargo.lock` and `desktop/host/Cargo.lock` are untracked.
- `desktop/app/resources/python/` contains the staged CPython payload, generated runtime archive and manifest. The local NSIS/MSI installers were built from this payload.

The PowerShell runtime packager is subject to the machine's script execution policy. Do not weaken or bypass that policy. If packaging validation is needed, use an approved method and verify the resulting staged runtime through the existing Rust bridge test.

## Update — repository sync, capability registry and memory v1 (4 December 2026)

- `integration/row-bot-v5.4.0` was fast-forwarded to `main` (`078cd91`); both branches were identical at that point. The local `docs/agent-handoff-context` checkout was superseded by `main`.
- `reuse/rowbot-progressive-capability-search` was merged: vendored Row-Bot lexical ranker (`third_party/licenses/row-bot/LICENSE`, provenance header), `skills.search` IPC and desktop skill search. The Rust window allowlist was updated for `skills.search`; without that, the command was unreachable from the UI.
- New `src/hlna/tools/registry.py`: `ToolSpec` declares identity, provider schema, risk, exact policy rule and handler once; `ToolRegistry` derives provider definitions, the default-deny policy and the brokered invocation path. `ChatService` now takes a `Toolset`.
- New `src/hlna/memory/store.py`: user-owned SQLite memory (preference/fact/project), bounded, deterministic lexical retrieval, desktop-only `memory.*` IPC, labelled prompt injection. The model cannot write memory in this slice.
- Commands added to the desktop allowlist: `skills.search`, `memory.list`, `memory.search`, `memory.add`, `memory.update`, `memory.delete`, `memory.clear`. The overlay deliberately has none of the memory commands.
- Local Windows validation for this slice: 146 Python unit tests pass, Rust host-policy tests pass, Vite UI build passes. GitHub Actions has not been re-run for this batch at the time of writing.
- Still open and unchanged: memory conflict resolution/retention, model-proposed memories with approval, system-information tool, provider abstraction, missions/tasks, voice, screen awareness, clean-machine installer proof.

Architecture detail: [CAPABILITY_REGISTRY_AND_MEMORY.md](../architecture/CAPABILITY_REGISTRY_AND_MEMORY.md).

## Update — system-information capability (4 December 2026)

- `system_information.read` is implemented and registered through the same `ToolSpec` as the calculator. It returns only `os_family`, `os_release`, `os_version`, `architecture`, `python_version`, `implementation` and `logical_cpus`, sanitized to 64 characters, and takes no arguments.
- Excluded by construction: usernames, hostnames, identifiers, network addresses, environment values, processes, installed software and paths. The module imports only `os` and `platform`; a test asserts no shell/subprocess/environment/file/network access appears in its source.
- The host default policy has one exact ALLOW rule for `system_information.read`; the broker audits allowed and blocked attempts identically to the calculator.
- Registry validation tightened: every declared property must be required (or the tool takes no arguments), keeping exact-argument matching unambiguous.
- Local validation: 155 Python unit tests, Rust host-policy suite, Vite UI build. GitHub Actions for the previous commit was still in progress when this was written; check both workflows before assuming green.
- Next: confirm CI, then the provider abstraction contract. Memory follow-ups stay gated on an explicit approval design.

Architecture detail: [SYSTEM_INFORMATION_CAPABILITY.md](../architecture/SYSTEM_INFORMATION_CAPABILITY.md).

## Update — activity journal and permissions surface (4 December 2026)

- `activity.list` (desktop only) projects the newest capability decisions: `occurred_at`, `tool_id`, `operation`, `risk`, `effect`, host `reason`, `mission_id`, `approved_by`. No fingerprints, request IDs, arguments or secrets; bounded 1–200 and ordered by the monotonic sequence column.
- `permissions.list` (desktop only) exposes `ToolRegistry.describe()` — the exact declarations the broker enforces — with no handlers and no invocation path.
- The overlay is denied both commands in the Rust window allowlist.
- `SQLiteAuditSink.recent()` added; storage triggers still make `capability_events` immutable.
- The desktop UI now has Activity and Permissions panels; the previously disabled nav items are gone.
- Local validation: 157 Python unit tests, Rust host-policy (5) and process bridge (10) suites, Vite build. CI was green on the previous commit `0c70828`; this batch was not yet through CI when written. The new panels have not been visually inspected in a running app.
- Product direction recorded: finish every feature on the current device as local-first before other machines or cloud. Cloud providers deferred; no second-provider abstraction.
- Next: missions/tasks v1 (persisted, bounded, cancellable steps visible in the activity journal), then memory supersession/retention review.

Architecture detail: [ACTIVITY_AND_PERMISSIONS_SURFACE.md](../architecture/ACTIVITY_AND_PERMISSIONS_SURFACE.md).

## Update — workspace-scoped read-only file access (4 December 2026)

- `WorkspaceGrants` stores user-granted folders in `workspace-roots.json` (atomic, strictly parsed, max 8). No grant means no addressable path. Relative paths, missing paths, non-folders, filesystem roots, UNC paths and duplicates are refused.
- New brokered tools: `workspace_files.list` and `workspace_files.read` (risk `read`, exact rules, audited). Listing caps at 200 entries; reading is UTF-8 only, ≤64 KiB, binary probe, credential-filename denylist. Both return relative paths only.
- Containment is checked after `Path.resolve()`, so `..`, absolute/drive-qualified paths and symlink escapes are refused; the error never echoes the absolute path.
- IPC: `workspace.list`, `workspace.add`, `workspace.remove` — desktop only; the overlay is denied.
- Desktop UI: Workspace panel with add/list/revoke; the disabled nav item is gone.
- Local validation: 172 Python unit tests, Rust host-policy (5) and process bridge (10) suites, Vite build. CI was green on `e35d780`; this batch was not yet through CI when written. Panels not visually inspected.
- Next: missions/tasks v1 (persisted, bounded, cancellable, journal-visible), then memory supersession/retention review.

Architecture detail: [WORKSPACE_SCOPED_FILE_ACCESS.md](../architecture/WORKSPACE_SCOPED_FILE_ACCESS.md).
