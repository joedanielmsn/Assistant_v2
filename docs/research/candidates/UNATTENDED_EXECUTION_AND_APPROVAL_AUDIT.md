# Unattended Execution and Approval-Path Audit

**Date:** 29 November 2026  
**Scope:** Source-level review of LaRuche and Sentient execution routes. This is a research record, not a foundation selection.  
**Repository home:** All HLNA plans, source, integration work, builds and releases belong in `joedanielmsn/Assistant_v2`. No separate HLNA application repository is to be created or used.

## Executive conclusion

Neither candidate's built-in permission system should be HLNA's final authorization boundary unchanged.

HLNA needs one deterministic, HLNA-owned capability broker. Every execution route must use it: attended chat, scheduled tasks, background routines, specialist agents, swarm workers, MCP, API/channel integrations, voice, browser actions, native desktop control, and deferred jobs. A UI approval card, a loopback API, a disabled-tool list, or a sandbox is not a substitute for this broker.

The broker must authorize the **specific action and arguments**, identify its origin and task, enforce policy immediately before execution, and record the result. A changed action must be re-evaluated. Unattended work must not turn an unavailable approval prompt into implicit consent.

## LaRuche — permission and invocation findings

Inspected source revision: [0bbf06ca800b4375ec58aeb2bfb4c033d5b91229](https://github.com/infinition/LaRuche/commit/0bbf06ca800b4375ec58aeb2bfb4c033d5b91229).

### Interactive permission semantics

In `laruche/laruche-essaim/src/permissions.rs`, `decision_permission`:

- Immediately denies tools classified `Dangerous`.
- Automatically allows a narrow string-classified read-only shell command.
- Otherwise delegates to the permission engine.
- Critically, maps `PermissionBehavior::Ask` to `Allow` whenever the tool's danger class is `Safe`.

Therefore, Ask mode is not a universal “ask before every unapproved tool” guarantee. The result depends on tool danger metadata and classification. At the inspected call site, an unknown tool danger lookup also falls back to `NiveauDanger::Safe`; this makes explicit tool provenance and default-deny handling important.

### MCP bypass

In `laruche/laruche-node/src/mcp.rs`, the MCP `tools/call` handler:

1. Checks the disabled-tools list.
2. Builds a default `ContextExecution`.
3. Calls `registry.executer(&name, arguments, &ctx)` directly.

This is separate from the interactive `butinage_pont` flow that calls `decision_permission` and can request an approval. MCP authentication/firewall checks (opt-in switch, token or loopback policy, and optional IP allowlist) establish who can reach the endpoint; they do not establish human consent for each action. The CLI MCP route is another direct registry-dispatch path and also needs a broker check.

### Implications

LaRuche has useful tool abstractions, typed danger metadata, a Rust registry, and a mature feature set. But adopting its current permission layer as the authority would leave multiple routes with different consent semantics. HLNA would need to route every invocation through a shared broker and remove any model- or classifier-based path that can silently convert an unresolved decision into authorization.

## Sentient — shared loop and unattended-route findings

Inspected source revision: [e6d599ccd25b762e61880bcea0a1e052dee8d0b8](https://github.com/existence-master/Sentient/commit/e6d599ccd25b762e61880bcea0a1e052dee8d0b8). License: AGPL-3.0-only; source reuse requires an explicit licensing decision.

### Strong attended-flow design

The shared `sentient/agent/loop.py` is used by chat, task execution, subagents, swarm workers and proactive work. Its `_plan_call` evaluates effective risk from the tool and arguments, applies persistent rules, checks read-only connections, evaluates outbound destinations, handles untrusted content, and uses an `ApprovalBroker` when `use_approvals=True`.

This is a strong reference architecture: risk is not determined only by a static tool label, and the approval system can present the concrete call for review.

### Regular task execution

The task executor explicitly calls the shared loop with `use_approvals=False`, documenting: “approving the plan is the approval.” This is broader than approving each exact runtime call. Some protections still operate: explicit Ask rules and certain special cases can pause/hold a task, untrusted-content outbound actions are held for a user answer, and second-look checks can hold suspicious actions. But the normal risk-based approval decision is not run for every call.

Before reuse, the plan-to-execution binding must be audited: the approved plan needs to constrain the tools, targets, arguments and action classes that the model may actually invoke. Plan approval alone must not become an open-ended permission grant.

### Swarm execution — critical gap

The task-service documentation explicitly states that swarm tasks skip approval. The swarm planner generates worker configurations, including `required_tools`; `select_tools()` then includes the registered tools from each selected plugin, subject to disabled/blocked/excluded checks, but does not restrict the set by risk level. Each worker runs the common loop with `use_approvals=False` and no policy callback.

The loop retains some safeguards (including untrusted-content outbound holds and explicit Ask-rule handling), but it skips the normal risk-based approval decision. A generated worker plan can therefore expose side-effectful plugin tools without the user approving the swarm plan or each exact action.

Required remediation if this path is reused:
- Swarm workers are read-only by default.
- A human explicitly approves the worker plan and its bounded tool/risk allowlist.
- Any write, send, purchase, execution or desktop action is handed back to the attended broker for exact-action approval.
- A planner cannot grant capabilities merely by naming a plugin or tool.

### Subagents and proactive work

Both routes use `use_approvals=False`, but they are not equivalent to the swarm path:

- **Subagents** pass a dedicated policy callback. It blocks subagent recursion, refuses effective risk `send` and `exec`, and refuses tools that the approval broker says require user approval. Their selected tool set also excludes high-risk tools without a risk function. This is a meaningful read/low-risk boundary, although it is still a separate policy implementation that HLNA should consolidate into its broker.
- **Proactive work** creates its context with origin `proactive`. The shared loop's unprompted-work restriction limits it to lookups and Sentient-internal changes. Its exact tool selection and any integration-triggered follow-on paths still need verification.

The general lesson is that unattended routes must be audited individually. A route using the shared loop does not automatically use the attended approval broker; safety depends on its origin, tool subset and supplied policy callback.

### Licensing and platform implication

Sentient is AGPL-3.0-only. HLNA must not copy or modify its code until the user has made an explicit decision about AGPL distribution and compliance. It can still be studied as an architectural reference. Its desktop-control scope also does not replace the separately researched Windows UIA/WGC and KDE Wayland portal adapters.

## HLNA broker requirements

1. **Single enforcement point:** no direct registry/tool execution from MCP, CLI, scheduler, agent, voice, API or UI paths.
2. **Default deny:** unknown tools, unregistered capabilities, missing metadata, stale grants and unavailable policy services fail closed.
3. **Exact-action consent:** approval binds to tool identity, normalized arguments, target, origin, task/run, and a short validity window.
4. **No model authorization:** LLM classification, planning, “second look”, generated tool metadata or model-generated approval text may inform the user but never grant authority.
5. **Unattended policy:** reads can be allowed only under a narrow, declared scope; writes/sends/exec/purchases/desktop input require an explicit pre-authorized capability or return to the user.
6. **Deferred work:** scheduling, queues, missions, watchers and delayed execution are treated as execution paths and re-authorized at run time.
7. **Sandbox separation:** sandboxing limits process impact; it does not authorize the action. The broker authorizes, then constructs the sandbox policy.
8. **Auditability:** record requested action, origin, decision, scope, user approval identity/time, execution result, and any denial reason without recording secrets.
9. **Tool provenance:** every capability has a stable ID, owner/source, version, risk class, argument schema, allowed targets and declared side effects.
10. **No bypass APIs:** internal interfaces should make broker-mediated execution the only supported way to invoke a capability.

## Current candidate implication

- **LaRuche:** strong Rust/Tauri whole-assistant candidate, but its interactive approval semantics and direct MCP/CLI dispatch mean the security core must be replaced or comprehensively wrapped.
- **Sentient:** strongest approval architecture reference, but regular tasks use broad plan-level consent and swarm/subagent/proactive paths disable the normal approval flow. AGPL requires a deliberate license decision before source reuse.
- **No foundation selected.** Continue comparing total replacement cost, packaging maturity, local-model fit, Windows-first proof-of-fit and Linux/CachyOS viability before asking the user for a foundation decision.

## Source files inspected

- LaRuche: `laruche/laruche-essaim/src/permissions.rs`
- LaRuche: `laruche/laruche-essaim/src/butinage_pont.rs`
- LaRuche: `laruche/laruche-node/src/mcp.rs`
- LaRuche: `laruche/laruche-cli/src/main.rs`
- Sentient: `sentient/agent/loop.py`
- Sentient: `sentient/agent/approvals.py`
- Sentient: `sentient/tasks/executor.py`
- Sentient: `sentient/tasks/swarm.py`
- Sentient: `sentient/tasks/service.py`
