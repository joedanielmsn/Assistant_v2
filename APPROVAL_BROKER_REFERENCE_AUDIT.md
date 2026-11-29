# Approval Broker Reference Audit

Research update: 2026-11-29

This document records a focused source-level review of Plumbq's Rust permission/approval design and a correction/qualification to the Sentient unattended-execution audit. These projects are architectural references; neither is selected as HLNA's foundation.

## Executive conclusion

Plumbq is currently the strongest newly inspected reference for the **shape** of an HLNA-owned action broker:

- The permission decision is deterministic application code, not model classification.
- Built-in assistant chat calls the same in-process MCP server as external MCP clients.
- The server owns authorization, approval waiting/cancellation and activity outcomes.
- Approval requests carry the actor, action summary, exact request/diff, environment, warnings and reason.
- Sensitive contexts can force approval even when a broad rule says Allow.
- Destructive and production-sensitive actions can require stronger confirmation.
- If no approver exists, the operation is denied; unanswered approvals expire after 120 seconds by default.

However, Plumbq's permission vocabulary and context are tightly coupled to its API-testing/workspace domain. Its code is not a drop-in general-purpose computer-use or operating-system action broker. Reuse should be evaluated at the small, well-separated primitives and tests level, not by transplanting its whole permission module unchanged.

## 1. Plumbq

Repository: https://github.com/talovicnedim/plumbq  
Inspected revision: `83af21e53ce5623e125e26f03f9289753c75bc38`  
Workspace license: MIT (declared in root Cargo.toml and inherited by Rust crates)  
Stack: Rust workspace, Tauri desktop shell, Svelte UI, MCP server, built-in assistant. Rust edition 2024; declared minimum Rust 1.90.

### 1.1 Strong architectural properties

**One execution path.** `crates/assistant/src/tools.rs` starts the application's MCP server in-process over a Tokio duplex stream and calls tools through that server. Its own documentation explicitly says permissions, approvals and activity logging therefore apply to assistant chat just as they do to external AI clients. This is an excellent pattern for HLNA: local agent, MCP clients, scheduled jobs and other entry points should call one internal action service rather than each having separate tool executors.

**Policy is code-owned.** `crates/core/src/permissions.rs` defines typed permission classes and Allow/Ask/Deny rules. `decide()` evaluates a permission plus a structured `PermissionContext`; it does not ask the model to assign risk. It denies forbidden operations and process-environment access unless enabled. Risk context such as production targets, unexpected hosts, secrets sent to a new host and URL repointing can elevate an otherwise allowed operation to Ask.

**Approval is tied to the proposed operation.** `crates/mcp/src/server/authorize.rs` builds a structured approval request containing the actor, tool, permission, action, exact request/diff, environment, warnings and reason. It waits for the approver and races the wait against cancellation. The authorization helper records outcomes such as ran, approved, denied and blocked.

**Separate approver implementations.** `crates/mcp/src/approval.rs` supports an in-process channel for the desktop app, private request/answer files for a separate stdio process, and an explicit `Nobody` mode. The latter denies any operation that needs approval. The stdio path does not approve itself; it writes a request for the app to answer. The source explicitly documents that another process running as the same OS user can write those files, which is an important trust-boundary limitation rather than a cryptographic identity guarantee.

**Timeout and cancellation.** The default approval timeout is 120 seconds. The app's channel path times out; the stdio file path polls for an answer and removes request/answer files when the wait ends. In the server authorization path, cancellation races the approval wait. This is a useful lifecycle pattern, but HLNA should prefer a typed authenticated IPC channel over filesystem polling where practical.

**Strong confirmation is differentiated.** The core permission model can mark approvals as strong. The product documentation describes typing the production environment name before production writes/deletes. Always-allow is deliberately unavailable for production writes, deletes and risky sends. The core checks the typed confirmation in Rust, not only in the UI.

**Shared activity.** Calls through chat and outside MCP clients use the same activity mechanism, with source attribution and redacted summaries.

### 1.2 Limitations for HLNA

- Permission classes are API-workspace-specific: reading a workspace, HTTP safe/write sends, editing request files, changing environments and destructive API-workspace changes. HLNA needs typed classes for files, shell/process execution, browser, desktop UI, screen capture, messaging, purchases, secrets, system settings and other OS capabilities.
- `PermissionContext` models production hosts, secrets, URL variables and environment access. HLNA needs target identity, data sensitivity, reversibility, privilege boundary, process ancestry, destination, scope, and whether the action is visible/foreground.
- A policy decision alone does not sandbox a process or constrain the OS. HLNA still needs a separate execution-isolation layer and OS permission adapters.
- The filesystem approval bridge shares the current user's trust boundary. For HLNA, use OS-protected IPC and validate the identity/permissions of the broker client; do not assume a request file proves which process created it.
- The MIT license is favourable, but every copied file still needs attribution and a source-reuse record. Inspect the full dependency tree and notices before reuse.
- The project is a young, domain-specific application; its tests and architecture should be independently validated before treating them as production-proven.

### 1.3 Reuse recommendation

**High-value reference; selective reuse candidate.** Study the typed policy decision, approval request representation, cancellation semantics, redaction/activity pattern, shared in-process MCP path and tests. Do not adopt its API-specific permission taxonomy as HLNA's final policy schema. Before copying any code, isolate the smallest modules, verify their dependency/licence boundaries, and write HLNA-specific policy tests.

## 2. Sentient unattended execution — qualification

Repository: https://github.com/existence-master/Sentient  
Inspected revision: `e6d599ccd25b762e61880bcea0a1e052dee8d0b8`  
License: AGPL-3.0-only (see the existing licensing audit; no code reuse decision made).

An earlier note correctly identified that task, swarm, subagent and proactive loops can call the shared agent loop with `use_approvals=False`. However, that fact alone does **not** mean every Ask-classified tool is executed without consent.

Further inspection of `sentient/tasks/executor.py` and `tests/test_approval_rules.py` establishes a more nuanced design:

- The task executor deliberately does not show the normal interactive approval card in its inner loop.
- The task executor has a separate pause/ask mechanism. Its module documentation says a run stops and waits if it reaches a tool configured as Ask, unless the user has already granted that tool permission for the task or a time window.
- The test `test_ask_in_unattended_runs_is_refused` asserts that an Ask-configured tool does not run when the unattended loop cannot ask.
- Other task safeguards include pausing after reading outside content before sending, dry-run support, source tracking, risk rules and explicit run budgets.
- Swarm workers are given tools selected from planner-requested plugin IDs. This is a meaningful exposure surface that still requires review: a selected plugin can contain multiple tools, so selection must not be mistaken for per-action authorization.
- An explicitly configured Allow rule/grant can permit an unattended action. HLNA must distinguish an intentional, narrowly scoped grant from an accidental bypass, and grants should bind to exact action classes, targets, expiry and provenance.

**Corrected conclusion:** Sentient's unattended paths skip the ordinary interactive approval mechanism, but the source and tests show a secondary Ask refusal/pause mechanism. Do not describe this as a blanket approval bypass. The remaining audit question is whether every unattended path, plugin tool, grant and risk override is consistently constrained and whether its policy can be adapted to HLNA's OS-level capabilities.

## 3. LaRuche — confirmed policy edge

Repository: https://github.com/infinition/LaRuche  
Inspected permission source: `laruche/laruche-essaim/src/permissions.rs`.

The function `decision_permission()` maps `PermissionBehavior::Ask` to `Allow` when the tool's declared danger is `NiveauDanger::Safe`. It also has a read-only shell allowlist. Therefore the configured Ask mode is not a universal "ask for every call" mode. This is a real product-policy choice, but it is unsuitable as HLNA's final safety contract without a stricter central broker and explicit treatment of tool metadata.

The earlier finding about LaRuche MCP remains: its MCP handler calls the registry executor directly after MCP firewall/authentication checks; that path does not itself invoke the interactive `decision_permission()` gate. MCP authentication/firewall and human action approval are different controls.

## 4. HLNA broker requirements derived from this audit

1. **Single choke point:** every execution path must call the same broker: chat, MCP, scheduled work, subagents, messaging, proactive actions, browser and desktop adapters.
2. **Default deny for unknown actions:** unregistered or unclassified action types must be denied, not treated as safe.
3. **Typed action contracts:** each action declares capability, target, exact arguments, data flow, side effects, reversibility and required isolation.
4. **Policy separate from model:** model-supplied risk labels, tool descriptions and plan approvals are never authoritative.
5. **Approval binds to exact action:** bind approval to canonical action name, normalized arguments, target/resource, session/task, policy version and expiry. Material argument changes require a new approval.
6. **Unattended grants are narrow:** explicit user grants need scope, expiry, revocation, audit provenance and hard exclusions. An Ask action with no interactive approver must stop/hold, never silently downgrade to Allow.
7. **Separate isolation from authorization:** approval does not make execution safe. Shell/code must also run inside a required sandbox profile; if isolation cannot be established, fail closed.
8. **Cancellation and timeout:** cancellation must reach the executor, not merely hide the UI prompt. Pending approvals expire and deny by default.
9. **Audit all outcomes:** log requested, allowed, approved, denied, blocked, cancelled and failed actions with redacted arguments and actor/source attribution.
10. **OS-specific constraints:** screen capture and computer control require explicit target/session scope, visible active state and immediate stop; screen awareness alone must not grant input control.

## 5. Next audit work

- Inspect Plumbq's core approval persistence, timeout, cancellation, and redaction tests; check whether a broker abstraction can be extracted without importing workspace/HTTP assumptions.
- Complete Sentient's route-by-route review, including task grants, swarm tool selection, subagents, proactive runs, messaging and MCP integrations.
- Compare these reference patterns against LaRuche's Rust execution graph and the proposed Arapuca sandbox boundary.
- Keep the foundation decision open until one candidate demonstrates a maintainable single execution path and practical Windows-first packaging, with a credible later KDE Wayland adapter.
