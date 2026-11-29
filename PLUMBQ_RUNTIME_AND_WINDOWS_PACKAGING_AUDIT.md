# Plumbq Runtime, Execution Coverage and Windows Packaging Audit

Research update: 2026-11-29

Repository: https://github.com/talovicnedim/plumbq  
Inspected source revision: `83af21e53ce5623e125e26f03f9289753c75bc38`  
License: MIT

This is a follow-up to `APPROVAL_BROKER_REFERENCE_AUDIT.md`. Plumbq remains a reference and selective-reuse candidate, not a selected HLNA foundation.

## 1. Execution coverage: what is actually protected

The server has one MCP `call_tool` entry point. It creates a call record with actor identity, cancellation token and settings snapshot, dispatches through its internal tool router, then records activity. Individual tools call the shared `authorize(Call)` method before performing side effects.

Source files inspected:
- `crates/mcp/src/server/mod.rs`
- `crates/mcp/src/server/authorize.rs`
- `crates/mcp/src/tools/send.rs`
- `crates/mcp/src/tools/requests.rs`
- `crates/mcp/src/tools/folders.rs`
- `crates/mcp/src/tools/import.rs`
- `crates/mcp/src/tools/runner.rs`

Coverage examples:
- HTTP requests are assessed for method, production host, secrets sent to a new host, unexpected destinations and forbidden content before authorization.
- File/request create, update and delete operations authorize before writing. Updates/removals include source/version checks to prevent applying an approval to a changed file.
- Folder create/rename/duplicate/remove/reorder operations authorize before mutation. Destructive removal also has a second core-level non-recursive check.
- URL imports authorize the download, then separately authorize the resulting workspace/environment changes. Protected production/hidden environments are refused.
- Batch folder runs build a complete plan, aggregate the highest permission requirement and contextual risk, show the request list in one approval, then pass the assessed request snapshots into the runner. The runner receives an agent-approved assessment and checks it before each send. This is better than a vague "approve this task" flag because the user sees the batch contents and the execution revalidates the approved request state.

Important limitation:
- This is a domain-specific API workspace. The audit establishes coverage for the inspected tool families, not a proof that every code path in the entire product is universally mediated. Future tools can still be introduced incorrectly unless the framework structurally forces all mutations through the broker. HLNA should make bypass structurally difficult: tool implementations should not receive raw privileged executors or direct OS handles.

## 2. Permission model quality

Plumbq's core policy has several useful design properties:
- Tool implementations assign a typed permission; the model cannot assign its own risk.
- Contextual hazards can override broad Allow rules and force Ask.
- Forbidden conditions and process-environment access can hard-deny.
- Production writes, destructive operations and URL repointing require strong confirmation.
- The default policy allows workspace reads and safe HTTP methods, asks for writes/edits/environment changes/destruction, and denies process-environment access.
- Read-only mode removes write-capable tools from the advertised MCP router, not merely relying on model instructions.

HLNA should extend the model:
- Avoid a single ordinal "risk level". Use capability + target + data-flow + side-effect + reversibility + execution-isolation requirements.
- A safe-looking tool annotation must never override policy.
- For computer control, screen capture and messaging, target and destination must be explicit.
- Read operations can still be sensitive: reading private files, screen contents, credentials or personal messages is not automatically harmless.
- Default-allow should be scoped to narrow, low-impact operations and known resources, not generic tool names.

## 3. Approval lifecycle and trust boundary

Plumbq's approval subsystem:
- Uses an in-process channel for the desktop app.
- Uses private request/answer files when a separate stdio MCP process needs the desktop app to approve.
- Has a `Nobody` approver which refuses actions requiring approval.
- Times out after 120 seconds by default.
- Removes pending request and answer files when the wait ends.
- Races the in-process approval wait against client cancellation.
- Checks strong typed confirmation in Rust.

The filesystem bridge documentation explicitly acknowledges that another process running as the same OS user can write the request/answer files. That is an honest and important trust-boundary statement. HLNA should prefer authenticated local IPC with OS peer identity where supported, bind approval to a nonce and exact action digest, and avoid treating same-user writable files as proof of a trusted approver.

A further HLNA requirement: approval must be consumed atomically once. The action digest should include normalized arguments, canonical target/resource, session/task, caller identity, policy version and expiry. Retries or changed arguments must not reuse approval.

## 4. Windows-first build and installer evidence

Plumbq has a credible cross-platform release workflow rather than merely listing Windows support:
- GitHub Actions builds on `windows-latest` for `x86_64-pc-windows-msvc`, plus macOS and Ubuntu.
- Release automation builds Rust MCP and CLI sidecars explicitly for each target and bundles them with the Tauri desktop app.
- Tauri produces Windows MSI and NSIS setup installers, plus Linux AppImage/deb/rpm and macOS DMG.
- Windows signing is optional and driven by repository secrets; unsigned installers are still produced.
- The release workflow pins GitHub Actions to commit SHAs and creates draft releases for inspection before publication.
- Release docs describe checking that the installed Windows folder contains the MCP and CLI sidecars.

This is useful build-pipeline evidence for HLNA's Windows-first plan. It does **not** prove that HLNA can inherit the same packaging unchanged: HLNA will have additional runtimes/models, OS automation adapters, sandbox binaries and possibly drivers/portal integrations. We should reuse the release pattern, not copy its assumptions blindly.

## 5. Runtime and resource implications

The desktop shell is Tauri with Svelte UI and Rust workspace services. The MCP server and CLI are separate Rust sidecars bundled with the app. This is a promising low-overhead foundation shape compared with an Electron + Python multi-process assistant, but there are no trustworthy comparative idle/active benchmarks in this audit. Do not claim a performance win without measuring equivalent workloads.

HLNA's runtime should keep optional capabilities lazy:
- No continuous screen capture unless explicitly enabled.
- No always-running browser or voice model unless in use.
- Local model server lifecycle should be user-controlled and independently monitored.
- Resource polling should be low-frequency or event-driven.
- Sandbox workers should start only for tasks that require them.

## 6. Current recommendation

Plumbq's architecture is now a **strong reference for HLNA's Rust-owned broker and single tool execution gateway**, and its Windows packaging workflow is a useful model.

It is not the whole assistant foundation: it is an API client, not a general personal assistant; its action taxonomy and workspace model do not cover HLNA's desired skills, memory, local model orchestration, browser, voice, desktop automation and proactive assistant behavior.

The most promising composition to investigate is:
1. A mature assistant runtime for conversation, tools, memory and model integration.
2. An HLNA-owned Rust broker inspired by Plumbq's typed policy/approval lifecycle.
3. A unified internal tool gateway so every runtime, MCP server, task scheduler and OS adapter reaches that broker.
4. Separate OS-specific desktop adapters (Windows UI Automation/Graphics Capture first; KDE Wayland portals later).
5. A sandbox runtime for untrusted code/process execution, independent of action authorization.

No code has been copied and no foundation has been selected.

## 7. Next checks

- Inspect Plumbq's dependency boundaries to estimate whether its policy and approval crates can be extracted cleanly.
- Verify every write-capable MCP tool in its router calls authorization and review the full tool list for omissions.
- Audit the assistant runtime shortlist against this broker interface.
- Compare Windows packaging and sidecar management across the remaining candidate foundations.
- Keep the user decision point for a consequential foundation/licensing choice, not minor implementation details.
