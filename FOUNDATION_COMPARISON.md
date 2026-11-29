# Foundation Comparison — HLNA v3

**Status:** Research shortlist; no foundation selected yet  
**Last reviewed:** 29 November 2026  
**Purpose:** Compare candidate projects by the role they could play in HLNA. This is a decision document, not an endorsement or a claim that code has been integrated.

## 1. Decision summary

| Candidate | Best potential role | Current recommendation |
|---|---|---|
| Pan-Agent | Complete desktop assistant + backend | Leading whole-app candidate; source audit required |
| Goose / oi-kit | Reusable agent runtime | Serious alternative to Pan-Agent backend |
| Open Interpreter Workstation | Workspace execution, durable goals, permissions | Selective component/pattern donor |
| Nod | Security architecture and computer-use patterns | Design reference; avoid importing full stack initially |
| Personal Jarvis | Specialist agents, routines, voice, knowledge workflows | Feature donor; inspect exact repository/revision |
| SenClaw | Rust/local-first architecture inspiration | Watchlist / compare selectively |
| sherpa-onnx | Offline voice primitives | Optional subsystem candidate |
| Screenpipe | Screen context capture | Not core; optional only after licensing/performance review |
| Taurus AI Shell / Zanto | Small Rust/Tauri agent experiments | Experimental references, not foundation choices |

## 2. Pan-Agent

**Potential role:** Start from an existing complete assistant rather than assembling every subsystem.

Reported strengths worth validating:
- Go backend with Tauri/React desktop application.
- Existing agent loop, tool catalogue, profiles, skills, scheduling, local persistence, and provider integration.
- May offer a relatively direct path to a working product.

Risks and questions:
- Confirm authoritative upstream: the GitHub mirror may not be the canonical development location.
- Inspect current maintenance, release status, issue backlog, and exact license at the candidate revision.
- Audit local API binding/authentication and trust boundaries. A localhost-only service is not automatically safe against other local processes.
- Linux desktop control has been described as X11/XWayland-oriented rather than fully native Wayland. Verify exact current behavior.
- Determine whether the shell, backend, database, and tool registry can be cleanly branded and adapted without a long fork.
- Confirm Ollama behavior, clean packaging, Windows support, process lifecycle, and resource use.

**Decision condition:** Choose Pan-Agent if its existing app is stable, secure enough to harden, compatible with the target platforms, and substantially reduces time to a useful release. Retain the Go backend if it is the best working engine; do not rewrite it in Rust for aesthetic consistency.

## 3. Goose and oi-kit

**Potential role:** Reusable runtime under an HLNA-owned desktop shell.

Why it deserves a serious evaluation:
- Goose is an established agent application with desktop/CLI/API forms, MCP extensions, local model support, and security controls.
- oi-kit exposes Rust runtime building blocks that may fit an HLNA/Tauri architecture without adopting Goose's entire product UI.
- The runtime's operation/state-machine approach may provide useful hooks for approval, validation, external events, cancellation, and session management.

Questions:
- Which oi-kit crates are stable and intended for external embedding?
- Can HLNA supply its own session storage, event persistence, and UI?
- Are approvals enforced at the operation/tool boundary or merely represented as UI prompts?
- Can actions be interrupted reliably, including child processes?
- What are the extension/tool APIs and license obligations?
- What is the integration and packaging cost compared with retaining Pan-Agent's existing backend?
- Does the runtime support the required local model/provider behavior without excessive custom adapters?

**Decision condition:** Prefer oi-kit if the embeddable Rust runtime is genuinely reusable, provides the lifecycle/policy hooks HLNA needs, and avoids importing a second desktop app. Do not choose it solely because Rust matches the host language.

## 4. Open Interpreter Workstation

**Potential role:** Durable workspace and task-execution patterns.

Potentially valuable concepts:
- Separate agent runtime from workstation shell.
- Local/remote execution backends.
- Explicit read-only/read-write modes and workspace scoping.
- Durable goals and reconnectable work.
- Versioned publication or output interfaces.

Questions:
- Which features are independently reusable and which are coupled to its runtime?
- What isolation is used on Linux and Windows?
- Can workspace boundaries be enforced outside model instructions?
- What are the license and dependency obligations for each selected component?
- Does it duplicate the chosen agent runtime or browser/computer-use engine?

**Decision condition:** Reuse a small, well-bounded subsystem only if it improves workspace safety or durable work without introducing a second orchestration stack.

## 5. Nod

**Potential role:** Security architecture reference and selective computer-use component evaluation.

Lessons to carry into HLNA:
- Enforce policy server-side/outside the model.
- Treat browser, app, and tool output as untrusted data.
- Keep secrets outside prompts and untrusted execution.
- Require explicit authorization for sensitive actions.
- Record actions and make computer-use stop controls visible.
- Separate trusted orchestration from untrusted execution environments.

Reasons not to adopt the full stack by default:
- Its stack is materially different from the desired Rust/Tauri/local-first architecture.
- It brings a heavier service/database/runtime footprint.
- Telemetry defaults and data flows require careful review.
- Linux Wayland limitations have been reported for some window-management actions.
- Security labels, approvals, and sandboxing must be examined in code rather than accepted as marketing claims.

**Decision condition:** Translate the security model into HLNA requirements. Import a component only if its boundary is clear, its license is compatible, and it does not duplicate HLNA policy.

## 6. Personal Jarvis

**Potential role:** Feature and workflow donor.

Study:
- Specialist/persistent agents.
- Delegation and handoff.
- Routines and scheduled tasks.
- Personal wiki/knowledge concepts.
- Voice and assistant interaction patterns.
- Skill or extension workflows.

Important caution: multiple unrelated projects use the name “Personal Jarvis.” Pin the exact upstream repository and revision before reviewing code. Verify the license at the chosen revision and for each module; repository history may contain license changes.

**Decision condition:** Borrow separable ideas or modules only. Avoid importing a second desktop shell, Python runtime, memory database, or agent engine wholesale.

## 7. SenClaw and smaller Rust projects

SenClaw is worth tracking because its Rust daemon, local-first posture, Flutter desktop, SQLite, permission model, scheduling, and multi-agent DAG concepts overlap with HLNA's goals. Taurus AI Shell and Zanto are useful experimental references for Rust/Tauri, Ollama, MCP, and approval UX.

These projects should not become foundations until their maturity, security, platform support, release process, and maintenance are stronger than the leading candidates. Small repositories can still contain useful isolated ideas.

## 8. Voice and screen context

### sherpa-onnx
Promising independent subsystem for offline speech recognition, TTS, VAD, and related audio processing. Evaluate runtime footprint, model quality, supported languages, model licenses, and packaging separately. Keep voice optional.

### Screenpipe
Do not make it a core dependency. Its current licensing/redistribution terms have changed from older releases, so review the exact version and commercial redistribution rights. Continuous capture may also be too expensive for the target hardware and can create privacy complexity. Prefer a later optional screen-context module with explicit opt-in and strong controls.

## 9. Browser and computer-use choice

Choose one primary browser automation engine after source inspection. Compare:
- Pan-Agent's built-in browser/tool implementation.
- Nod's computer-use/browser approach.
- Browser Use as an independent candidate.
- Open Interpreter's execution/workspace boundary where relevant.

Do not combine several engines. Browser automation and OS computer control are separate capabilities. Validate native Wayland, XWayland, X11, and Windows independently. A capability that is unavailable on one platform should be clearly disabled or described, not silently simulated.

## 10. Weighted decision rubric

Score each candidate 1–5 and attach evidence or a source link. Do not score a criterion without inspecting the implementation or reliable documentation.

| Criterion | Weight |
|---|---:|
| Existing usable functionality / time saved | 20 |
| Security and permission enforcement | 15 |
| Maintainability and code boundaries | 12 |
| Linux platform compatibility, including Wayland | 12 |
| Windows support | 8 |
| Local model/provider support | 8 |
| Persistence, cancellation, and durable work | 8 |
| Packaging and fresh-install experience | 7 |
| Resource footprint | 5 |
| License and provenance clarity | 5 |
| **Total** | **100** |

A high score cannot override a disqualifying license, unsafe authority model, or unacceptable platform limitation. Record unknowns as unknown, not as neutral scores.

## 11. Focused proof-of-fit

Run the same small proof for the two finalists:
1. Launch on the target Linux environment.
2. Connect to the existing local Ollama service.
3. Complete a basic conversation.
4. Invoke a harmless read-only tool.
5. Trigger an approval and verify that the tool cannot proceed before approval.
6. Change the arguments and confirm the previous approval does not authorize the changed action.
7. Cancel an in-progress operation and confirm child work is stopped or safely contained.
8. Persist and reopen the session.
9. Package a minimal runnable build or demonstrate a credible bundling path.
10. Record memory/CPU/VRAM behavior at idle and during the proof.

Reuse upstream tests. Do not build all HLNA features during this spike.

## 12. Decision record template

For the chosen foundation, record:
- Candidate and authoritative upstream URL.
- Exact commit/tag and date inspected.
- License and third-party obligations.
- Selected components and exact source paths.
- Components explicitly excluded.
- Required patches and adapters.
- Platform limitations.
- Security gaps and mitigations.
- Packaging plan.
- Evidence from the proof-of-fit.
- Fallback candidate and trigger for switching.
