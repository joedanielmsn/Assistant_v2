# Sentient Policy Engine and MCP Trust-Boundary Audit

Research update: 2026-11-29

Repository: https://github.com/existence-master/Sentient  
Inspected revision: `e6d599ccd25b762e61880bcea0a1e052dee8d0b8`  
License: AGPL-3.0-only. No source reuse decision has been made.

This audit follows `APPROVAL_BROKER_REFERENCE_AUDIT.md`. It materially strengthens Sentient's standing as a security-design reference, while also clarifying the integration and licensing constraints.

## 1. Lasting rules are more sophisticated than a basic Allow/Ask/Block toggle

Sentient's accepted ADR 0016 defines per-tool and per-plugin rules: Allow, Ask, Never, Only if I asked, and Hand it to me. Tool-specific rules override app-wide rules. The policy is deterministic code; models and outside content cannot loosen it.

Key behaviours:
- Never removes a tool from model/planner listings and rejects direct calls in code.
- Ask cannot be silently downgraded when no human is available. Tasks pause and ask; subagents and swarm workers refuse.
- Allow is user-configured, but purchases remain excluded and scripts cannot inherit broad send/exec authority.
- Read-only connections remove write tools and recheck the restriction immediately before execution.
- A rule changed to Never while an approval is pending is checked again immediately before the tool runs.
- Rules are read live by running scripts, so a long-running script cannot keep stale permissions.
- Hand it to me allows lookups but never executes actions that change, send, delete or run; it produces a preview for the user.
- Only if I asked derives from the user's actual chat-turn text, not model-generated text, attachments, tool output or outside content. Unattended runs cannot claim that the user asked just because a task brief or approved plan mentions an action.

These are useful policy semantics for HLNA, especially the distinction between user intent, persistent permissions, task grants and model-generated plans.

## 2. Task approvals and scoped grants

Sentient's task executor uses the shared agent loop with ordinary interactive approvals disabled, but a separate task-approval mechanism holds and pauses a run when it reaches Ask. A user can approve once, for the task, for a time window, or always, depending on what the approval card offers.

The grant design is notably constrained:
- A task grant ends with the task.
- A timed grant expires.
- Grants cover only one tool and only up to the risk level the user approved.
- Purchases, calls after outside content, tools configured to ask every time, raised risks and running code are restricted to one-call approval or remain unavailable.
- Never rules, read-only connections, unresolved rule proposals and unprompted-work limits take precedence over grants.
- A wider answer than the request offers is reduced to once, preventing the client from widening consent.
- A task's held call is recorded as a placeholder before execution; if the app restarts mid-call, it is not repeated blindly.

This is a strong reference for permission scope and recovery semantics. HLNA should not copy its exact UI choices without deciding which capabilities can safely receive time-limited or task-scoped grants.

## 3. Protection against untrusted content and data exfiltration

ADR 0018 addresses the "lethal trifecta": private data access, untrusted content and an ability to send data out.

Sentient tags tools with:
- `untrusted_output`: whether a result can contain content written by someone else;
- `exfiltrates`: whether a call can send data out, including cases below a coarse send-risk category;
- `url_fn`: the URL a browser/fetch action loads.

When a chat or task reads untrusted content, the run is marked with the source. Thereafter, calls that send, execute or otherwise exfiltrate data require the user, even if the global mode or a lasting Allow rule would otherwise permit them. The mark persists for the rest of the chat or task and is reconstructed from task history on resume. Subagents inherit the mark. Swarm workers and subagents cannot ask, so they refuse held actions.

This is a particularly valuable model for HLNA. A website, document, email or screenshot should not be able to steer the assistant into sending private local data elsewhere merely because the user previously enabled a broad Allow rule.

Limitations to examine before adoption:
- Tool annotations and per-call risk functions must be correct and complete. A new tool with incorrect metadata can weaken the policy.
- The system uses heuristics for URL data-carrying paths and trusted-source categories; HLNA should not rely on URL heuristics as the only data-loss prevention.
- A same-origin site can still receive data in some cases; the ADR accepts this usability trade-off for previously visited sites.
- The mechanism protects tool calls, not every possible covert channel. Model-provider requests, logs, crash reports, clipboard, local IPC and extensions need separate data-flow controls.

## 4. MCP: a strong reference for treating external agents as untrusted callers

ADR 0034 is unusually thoughtful. Sentient exposes itself to other agents through a separate thin MCP process, not a second implementation of its engine.

Important protections:
- MCP is off by default and checked live before every call.
- The MCP server has a dedicated narrow token stored in the OS keychain, not the all-powerful gateway token.
- The token only authorizes specific route/method pairs.
- The MCP process follows a dynamic engine discovery file, but proves engine identity with a nonce/HMAC challenge before sending credentials, and re-proves before every call to prevent stale-port token disclosure.
- The MCP client is explicitly treated as outside content. Its text is not the user's own words and cannot approve actions.
- The exposed tool set is a whitelist rather than the entire internal tool registry.
- External task creation is marked as outside content and the task plan must wait for the user's approval.
- Memories created by external MCP apps are held for review by default.
- Chat turns steered by an external MCP app are treated as outside content; sensitive actions still go through the engine's own approval system.
- Approval questions are surfaced in the app and as notifications rather than being lost in an MCP event stream the client may discard.

This is a good pattern for HLNA's MCP design: a narrow capability token, default-off exposure, caller identity/provenance, route allowlists, one authoritative engine, and no trust in external model text as user intent.

## 5. Runtime implications and integration cost

Sentient's policy model is distributed across the agent loop, registry, task executor, sandbox bridge and API/MCP boundaries. The ADR explicitly requires every new tool-running surface to use the shared loop or apply the same policy helpers itself. This is mature policy thinking, but it also means extracting a standalone broker is not trivial.

Potential integration approaches:
1. **Reference-only:** reimplement the concepts in an HLNA-owned Rust broker. This avoids importing AGPL code and allows OS-specific action contracts.
2. **Process boundary:** run Sentient as a separate assistant runtime and expose a narrow tool gateway. This is architecturally possible, but Sentient's AGPL obligations and Python runtime/packaging footprint need to be considered.
3. **Direct source reuse:** only after the user explicitly accepts AGPL-3.0-only implications and a file-by-file dependency review. Do not assume that copying isolated Python modules avoids copyleft obligations.

## 6. Updated assessment

Sentient should be considered one of the strongest **policy and safety design references** reviewed so far, particularly for:
- persistent tool rules and precedence;
- task-scoped and time-limited grants;
- outside-content provenance and exfiltration gating;
- unprompted-work restrictions;
- narrow external MCP capabilities and token identity;
- restart-safe task approval handling.

It is still not a confirmed HLNA foundation. Its AGPL-3.0-only licence, Python/Electron packaging, and policy distributed across several execution surfaces are major practical considerations. Its desktop automation coverage also does not provide the Windows UIA/WGC plus KDE Wayland portal layer HLNA needs.

## 7. HLNA design requirements added by this audit

1. Track provenance of every external input and tool result, including screenshots, browser content, documents, email and MCP.
2. Keep user-authored intent distinct from model output, plans, attachments and tool results.
3. Apply policy at execution time and recheck immediately before side effects.
4. Make persistent rules deterministic, explicit, revocable and scoped to tool/capability/target.
5. Treat a task plan approval as approval of a plan, not blanket approval of all future arguments or destinations.
6. Give unattended tasks a pause/approval channel; subagents without a trusted approver must refuse rather than auto-allow.
7. Treat external MCP clients as untrusted applications with their own narrow credentials and explicit capabilities.
8. Protect sensitive sends after reading untrusted content, regardless of broad Allow settings.
9. Keep user-visible handoff as a first-class outcome, not merely Allow or Deny.
10. Ensure policy remains enforced across restarts, retries, background work and all alternate entry points.

No code has been copied and no foundation has been selected.
