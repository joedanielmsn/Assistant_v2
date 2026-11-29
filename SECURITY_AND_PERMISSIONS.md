# HLNA v3 — Security and Permissions Architecture

**Status:** Required design baseline  
**Principle:** The model proposes actions; deterministic HLNA policy decides whether they may execute.

## 1. Trust model

HLNA must assume that model output can be mistaken or manipulated, and that external content may be hostile. Treat the following as untrusted:
- User-provided documents and files unless explicitly classified otherwise.
- Web pages, browser content, emails, messages, and search results.
- Tool outputs, command output, logs, and data returned by external services.
- Instructions embedded in retrieved memory or skill content.
- Outputs from specialist agents and third-party MCP servers.

Untrusted content may inform a decision, but it cannot grant permissions, change policy, reveal secrets, or authorize another tool call.

## 2. Separation of responsibilities

**Model/agent:** Understand intent, propose a plan, select from available tools, explain results.

**HLNA policy engine:** Evaluate tool, arguments, target, workspace, agent identity, task context, user policy, and risk. Return Allow, Log, Ask, or Block.

**Tool broker:** Validate arguments, enforce scope, invoke the tool, enforce timeouts/cancellation, redact outputs, and record an audit event.

**UI:** Show the proposed action and consequences, obtain approval where required, and provide pause/stop/revoke controls.

The model must never be the authority that approves its own action. UI-only checks are insufficient; enforcement belongs in the broker or trusted host boundary.

## 3. Permission outcomes

- **Allow:** a narrowly defined low-risk action proceeds under an explicit user policy.
- **Log:** the action proceeds under a defined policy and is recorded and visible.
- **Ask:** execution pauses until the user approves the exact action.
- **Block:** the action is unavailable and cannot be overridden by model persuasion.

Defaults should be conservative. Users may configure trusted scopes, but broad “allow everything” modes should not be the default or the easiest path.

## 4. Capability scopes

Represent permissions as capabilities, not a single global trusted/untrusted switch.

Potential capability families:
- Read: inspect approved files, folders, or application data.
- Write: create or modify data within approved locations.
- Execute: run an approved program or bounded operation.
- Connect: access an approved network host or external service.
- Browser: navigate, inspect, and interact with a browser session.
- Computer control: interact with desktop UI under explicit platform-specific policy.
- Persist/schedule: save a routine or create future/background work.
- Capture context: access microphone or screen context, only when separately enabled.

A grant should be scoped where practical by:
- Tool and operation.
- Workspace or path.
- Target application or network destination.
- Agent identity.
- Mission/task.
- Duration or expiry.
- Whether the action is interactive or background.

Do not grant a specialist agent more authority than the parent task has. Delegation should normally narrow permissions, not expand them.

## 5. Approval semantics

An approval is bound to a canonical representation of:
- Tool identifier and version.
- Exact arguments and target.
- Workspace and relevant resource scope.
- Agent and mission identity.
- Risk category.
- Expiry or one-time/reusable scope.

If any material argument, target, or scope changes, ask again. Do not interpret “approve this file read” as approval for a directory write or command execution. Display the action in plain language, including relevant path, destination, and expected effect.

Approvals should be:
- One-time by default for sensitive actions.
- Revocable.
- Expiring.
- Recorded with the result.
- Separate from persistent settings changes.

## 6. Secret handling

- Store credentials in an OS-protected secret store where available.
- Never place raw API keys, passwords, or tokens in model prompts.
- Do not expose secrets to browser pages or arbitrary code execution.
- Redact secrets from logs, task summaries, and tool outputs.
- Keep provider credentials separate from agent-readable settings.
- Require explicit confirmation before connecting an external account or sending private data to a cloud provider.

## 7. Process and workspace isolation

Prefer least privilege and OS-native isolation where feasible. Separate:
- Trusted host and policy engine.
- Agent/model orchestration.
- Untrusted tool execution.
- Browser content and downloaded files.

Workspace boundaries should be enforced by the host or sandbox, not just by a prompt saying “stay in this folder.” Use allowlisted paths, safe path resolution, and protection against traversal and symlink escapes. Execution should use timeouts, resource limits, and cancellation.

A sandbox is defense in depth, not proof that arbitrary code is safe. Document what is and is not isolated on each OS.

## 8. MCP and extension policy

Treat MCP servers and extensions as third-party code:
- Show publisher/source and version.
- Declare tools, network access, filesystem access, and permissions.
- Require review before installation.
- Grant per-server and per-tool scopes.
- Keep secrets out of extension configuration unless required and safely stored.
- Allow disable, revoke, and uninstall.
- Record calls and errors.
- Do not trust tool descriptions as policy.

## 9. Browser and computer use

Browser content is untrusted. It cannot instruct HLNA to override system policy or disclose secrets. Sensitive actions—submitting forms, sending messages, purchases, account changes, destructive operations, or publishing—require approval unless a narrowly scoped user policy explicitly says otherwise.

Provide visible indicators for active computer control and an immediate stop control. Distinguish browser automation from desktop-wide control. Validate native Wayland and Windows separately; do not claim support for unsupported actions.

## 10. Audit and recovery

Record:
- Who/what proposed the action (assistant, specialist, skill, schedule).
- Tool and normalized arguments (with secrets redacted).
- Policy decision and reason.
- Approval identity/time/scope if applicable.
- Start/end, outcome, and error.
- Any created/modified artifacts.

The activity history should be understandable to a non-developer. Offer undo only when a reliable inverse operation or versioned backup exists. Never promise rollback for irreversible external actions.

## 11. Threat scenarios to design against

- Prompt injection in a webpage or file.
- Malicious MCP server or skill.
- A specialist agent attempting to exceed parent permissions.
- Changed arguments reusing an old approval.
- Local process calling an exposed localhost API.
- Path traversal or symlink escape.
- Secret leakage through prompts, logs, or tool output.
- Background mission continuing after cancellation or app shutdown.
- Screen or microphone capture remaining active after the user believes it is paused.
- A compromised model provider or cloud endpoint.

## 12. Minimum acceptance criteria

Before enabling tool execution:
1. Policy runs outside the model.
2. Every tool call passes through a broker.
3. Tool schemas and arguments are validated.
4. Sensitive calls pause for exact-action approval.
5. Changed arguments require new approval.
6. Specialist agents cannot escalate permissions.
7. Untrusted content cannot authorize actions.
8. Secrets are not included in prompts or ordinary logs.
9. Stop/cancel is available and tested.
10. Actions appear in a reviewable history.
11. Unsupported platform controls are disabled or clearly disclosed.
