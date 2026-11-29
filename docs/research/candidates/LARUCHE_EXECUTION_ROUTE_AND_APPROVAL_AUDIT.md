# LaRuche Execution-Route and Approval-Boundary Audit

**Repository:** https://github.com/infinition/LaRuche  
**Inspected revision:** `0bbf06ca800b4375ec58aeb2bfb4c033d5b91229`  
**License:** MPL-2.0  
**Audit date:** 2026-11-30  
**Scope:** Verify whether every execution origin reaches the same approval/policy boundary. This is a source inspection, not a runtime penetration test.

## Executive finding

LaRuche remains a credible feature-rich desktop/runtime candidate, but its current execution architecture does **not** provide one universal authorization boundary. Its interactive agent path has a layered approval mechanism, while its MCP server dispatches tools directly through the registry. The registry enforces disabled-tool state and JSON-schema argument validation, but it does not itself enforce the interactive permission decision or request human consent.

The project’s own `wiki/Security.md` also documents an autonomous-mode fallback that can allow unresolved actions when no human is reachable unless strict approval is enabled. The same document says shell execution runs with the node process's user privileges unless the optional Docker sandbox is enabled. These are explicit architectural constraints, not hypothetical concerns.

**HLNA conclusion:** Do not adopt LaRuche unchanged as HLNA's security authority. It could still be evaluated as a UI/runtime foundation, but all execution origins would need to be routed through an HLNA-owned broker, with external MCP treated as an untrusted caller and arbitrary host execution disabled unless a real sandbox is established.

## Evidence and route analysis

### 1. Interactive agent execution

The default engine is the newer Butinage engine. Its bridge implements the engine's tool trait and calls the shared `AbeilleRegistry`. The permission helper in `laruche-essaim/src/permissions.rs` has several important semantics:

- Tools marked `NiveauDanger::Dangerous` are denied outright by this helper.
- A narrow read-only shell allowlist is auto-allowed.
- Other calls are evaluated against the configured permission engine.
- Crucially, a configured `Ask` result is converted to `Allow` whenever the tool is classified `NiveauDanger::Safe`.

This means the meaning of Ask depends on the tool's danger classification. A future or incorrectly classified side-effecting tool marked Safe can avoid the prompt.

The separate smart-approval module (`approbation.rs`) models a more layered decision: user deny rule, already-approved pattern, security reviewer, then human approval or autonomous fallback. Its pure decision function makes the fallback explicit:
- if a human is available, ask;
- if no human is available and autonomous permissive mode is on, allow;
- otherwise refuse.

The bridge supplies `autonome_permissif: !config.approbation_stricte`. Therefore strict mode is necessary to make unresolved autonomous calls fail closed. This setting is meaningful, but HLNA should not depend on a user remembering to enable it: fail-closed should be the invariant.

### 2. MCP HTTP and stdio execution

The HTTP MCP handler applies a separate MCP firewall: opt-in server, IP allowlist, token, and refusal-rate controls. It then calls `handle_mcp_request`.

The `tools/call` handler:
1. checks whether the tool is disabled;
2. constructs a default `ContextExecution` carrying the disabled-tool list;
3. calls `registry.executer(name, arguments, context)` directly.

The stdio server uses the same request handler and dispatches in the same way. Neither path supplies the interactive agent's approval channel or invokes the interactive permission/approval decision helper.

The registry's `executer` method enforces disabled-tool state, schema validation/normalization, execution, and secret masking. It does **not** enforce user approval. Therefore:
- MCP firewall/authentication is not equivalent to authorization for a specific action.
- A valid MCP client can invoke registered tools that are not disabled without going through the interactive approval UI.
- The same bypass applies to the local stdio integration, subject to the trust boundary of whoever can launch that process.

This is the decisive issue for HLNA's intended unified permission center.

### 3. Registry strengths worth reusing

The registry has useful engineering properties:
- a single dispatch function for registered tools;
- server-side JSON-schema validation and normalization;
- disabled-tool enforcement at dispatch, not merely hidden tool listings;
- tool provenance metadata (`Builtin`, `Forged`, `Mcp`);
- protection against an external tool silently replacing a built-in tool with the same name;
- output secret masking before results return to the agent.

These are good implementation ideas, but they do not replace a capability/approval broker. The current registry is an execution dispatcher with input validation, not a complete security boundary.

### 4. Autonomous work, cron, watchers, missions

The security documentation explicitly states that when no human is reachable in autonomous contexts such as cron, watcher, or scout runs, an unresolved call runs by default unless `approbation_stricte` is enabled.

The approval module confirms this is intentional historical behavior: scheduled and background work is expected to continue rather than stall. That is a product choice, but it is not compatible with HLNA's desired default-deny posture for unapproved side effects.

For HLNA, scheduled and background jobs must receive narrowly scoped, pre-authorized capabilities at creation time. They must not inherit a general ability to execute arbitrary tools merely because no approval UI is present.

### 5. Sandbox and host privileges

The project's security documentation says shell, Python, and other tools execute in the node's own process with the current user's rights by default. Docker sandboxing is opt-in through `ESSAIM_SANDBOX_DOCKER=1`; if Docker is absent or the option is not enabled, execution is bare on the host.

That conflicts with HLNA's fresh-Windows-install requirement: users should not need to install Docker or another external runtime just to get safe defaults. A packaged app must never silently fall back from isolation to host execution.

### 6. HTTP service posture

LaRuche documents loopback binding by default, strict CORS, and auth guards on mutating routes. The MCP HTTP endpoint has its own token/IP gate. This is better than an unauthenticated LAN service, but a loopback API is still reachable by local processes and browser-origin attacks must be considered. HLNA should prefer authenticated, process-bound local IPC where possible, validate origins/hosts for any local HTTP surface, and authorize each requested action independently of transport authentication.

## Reuse assessment

| Component | Assessment | HLNA treatment |
|---|---|---|
| Desktop UI and broad assistant workflows | Strong candidate | Continue fit/packaging evaluation |
| Agent loop, provider fallback, tool schemas | Useful | Reuse only behind HLNA-owned interfaces |
| Tool registry and schema validation | Useful reference | Keep dispatch separate from authorization |
| Approval UI and reviewer flow | Useful UX reference | Rebuild/route through one broker |
| MCP HTTP/stdio surfaces | Not safe as-is for HLNA policy | Put behind broker; external callers get no implicit authority |
| Cron/watchers/background execution | Useful feature set, unsafe default autonomy | Require scoped grants and fail-closed behavior |
| Shell/Python execution | Not acceptable as default host execution | Disable or route to a verified packaged sandbox |
| Secret masking/provenance | Useful | Preserve and strengthen |

## Required changes if LaRuche is selected

1. Introduce one HLNA-owned action broker with typed action requests and stable tool identity.
2. Require every execution origin—interactive chat, MCP HTTP, MCP stdio, scheduled jobs, watchers, missions, subagents, messaging, and API-triggered work—to call the same broker.
3. Bind approval to the exact normalized action, arguments, target/resource, caller identity, and run/task ID. Revalidate immediately before side effects.
4. Make unknown tools and unknown action types deny by default. A tool's `Safe` label must not override an explicit Ask/deny policy.
5. Treat MCP authentication as caller authentication only, never as consent to perform arbitrary actions.
6. For unattended work, require an explicit scoped grant created by the user; otherwise refuse actions needing approval.
7. Disable arbitrary shell/code execution until a packaged, independently verified sandbox is available. Never fall back to host execution.
8. Add tests proving that each route cannot bypass the broker, including stale/disabled tool names, MCP direct calls, cron, watcher, subagent, and messaging entry points.

## Updated candidate position

LaRuche remains on the shortlist as a broad desktop assistant/runtime candidate because its Rust/Tauri foundation, Ollama/local-model support, memory, tools, browser, voice, and packaged Windows release path could reduce implementation work.

However, it is **not** a drop-in HLNA security foundation. The MCP dispatch split and permissive autonomous fallback increase the integration burden materially. The current evidence supports a modular approach: choose a mature product shell/runtime for features only if its execution surfaces can be reliably intercepted, and keep authorization, sandbox selection, and trust policy owned by HLNA.

No source code has been copied into Assistant_v2. No foundation has been selected.
