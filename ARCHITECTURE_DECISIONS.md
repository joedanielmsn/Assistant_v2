# HLNA v3 — Architecture Decision Log

This log records decisions and their status. Proposed decisions are not implementation facts.

## ADR-001 — Reuse-first development

**Status:** Accepted  
**Decision:** Prefer mature existing applications and components over custom implementation. Keep custom code focused on HLNA identity, integration, permissions, OS compatibility, resource management, and genuine gaps.  
**Reason:** Reduce solo-development burden and avoid rebuilding mature functionality.  
**Revisit when:** A reused component is materially unsuitable, unmaintained, insecure, incompatible, or license-incompatible.

## ADR-002 — Local-first product

**Status:** Accepted  
**Decision:** Local models and local data are the default. Ollama is the primary provider; llama.cpp is optional. Cloud providers are opt-in.  
**Reason:** Privacy, control, and operation without mandatory cloud services.

## ADR-003 — No telemetry or product analytics

**Status:** Accepted  
**Decision:** HLNA must not collect product analytics or telemetry. Troubleshooting logs should be local and minimize sensitive content.  
**Reason:** Explicit user privacy requirement.

## ADR-004 — One canonical memory system

**Status:** Accepted  
**Decision:** Use one canonical memory/data API and initially evaluate SQLite + FTS5. Add vector retrieval only when measured needs justify it.  
**Reason:** Avoid duplicate stores, complexity, and inconsistent deletion.

## ADR-005 — Permission enforcement outside the model

**Status:** Accepted  
**Decision:** Deterministic policy must gate every tool call. Exact-action approval, least privilege, secret separation, and visible action history are required.  
**Reason:** Model instructions alone are not a security boundary.

## ADR-006 — Screen awareness is optional

**Status:** Accepted  
**Decision:** Screen capture is off by default, separately enabled, visibly indicated, pausable, disableable, and subject to retention/deletion/resource controls. Screenpipe is not a required core dependency.  
**Reason:** Privacy, performance, Wayland, and licensing concerns.

## ADR-007 — Foundation is not yet selected

**Status:** Open  
**Candidates:** Pan-Agent complete app; Goose/oi-kit runtime; selective Open Interpreter components.  
**Decision gate:** Source audit, license audit, platform review, and a focused proof-of-fit.  
**Do not:** choose based only on language preference or README feature lists.

## ADR-008 — Desktop shell direction

**Status:** Proposed  
**Preference:** Tauri + React + TypeScript with Rust host.  
**Caveat:** Retain a candidate's existing shell if it is materially more practical and does not compromise HLNA's requirements. Avoid maintaining two shells.

## ADR-009 — One execution engine and one browser engine

**Status:** Accepted  
**Decision:** One active agent runtime and one primary browser automation engine. Other projects can contribute isolated libraries or patterns, not parallel orchestrators.  
**Reason:** Reduce duplication and integration complexity.

## ADR-010 — Focused testing, not no testing

**Status:** Accepted  
**Decision:** Reuse upstream checks and keep integration tests focused, but do not skip installation, persistence, permission, cancellation, security-sensitive, and release-critical validation.  
**Reason:** Reduce wasted cycles without shipping unsafe or unusable software.


## ADR-011 — Three foundation finalists after initial source audit

**Status:** Open — no selection yet  
**Date:** 29 November 2026

**Decision:** Advance Pan-Agent, Interpreter Workstation, and Goose/oi-kit to a focused proof-of-fit. Do not yet select a foundation.

**Trade-offs:** Pan-Agent offers Tauri/React + Go and substantial existing features, but its documented unauthenticated localhost API, plaintext .env credentials, threat-model exclusions, and X11/XWayland-only Linux PC control conflict with HLNA's desired security/platform posture unless addressed. Interpreter Workstation offers an OIX/workstation split, durable goals, and structured per-agent/workspace grants, but its Electron host and larger runtime/build stack may conflict with resource and simplicity goals. Goose/oi-kit offers the cleanest Rust embedding boundary, but HLNA must implement approval policy, persistence, tools, UI, and product integration.

**Next gate:** Run the same minimal proof on all three: local Ollama chat, harmless tool call, exact approval, changed-argument reapproval, cancellation, persisted session reopen, and a realistic Linux packaging route. Include a Wayland capability check.


## ADR-012 — Windows-first initial validation

**Status:** Accepted for execution sequencing  
**Date:** 29 November 2026

**Decision:** Begin the first foundation proof-of-fit and initial usable milestone on Windows because the user currently cannot access the CachyOS machine. Keep Linux/CachyOS as a required supported platform and defer its hands-on validation until access returns.

**Reason:** Use the environment currently available to make progress without blocking the project. The first proof should prioritize local Ollama chat, tool execution, exact-action approval, changed-argument reapproval, cancellation, persistence, and a credible Windows installer path.

**Platform caveat:** Windows-first does not mean Windows-only. Linux desktop automation must be evaluated separately for X11, XWayland, and native Wayland. A candidate's X11 support must not be represented as native Wayland support.

**Revisit when:** The user regains access to CachyOS and the Linux-specific packaging and desktop-control proof can be performed.


### ADR-011 clarification — Goose whole-app and oi-kit are separate reuse paths

The Goose candidate includes two distinct options: reuse the complete Goose Desktop + Rust CLI/ACP product, or embed oi-kit-agent/providers inside an HLNA-owned Tauri shell. The whole-app route uses Electron and has a default Auto tool mode that must be changed for HLNA's permission requirement; the embedded route leaves storage, effects, permissions, host tools and UI to HLNA. Both remain unselected.


### ADR-011 update — Pan-Agent whole-app status revised

Pan-Agent remains a candidate source for its Tauri/React shell patterns and Windows-native Go automation, but not as the presumed ready-made full desktop agent. The stock desktop chat request does not send tool schemas; the API only executes tool calls when a caller supplies them. The registry catalog is not a working tool-in-chat integration and the UI toggle handler is unimplemented. Keep Pan-Agent components in the reuse register; prioritize a focused Goose Desktop / oi-kit proof for the main agent runtime. This does not select a foundation.


## ADR-013 — Reopen foundation and technology choices

**Status:** Accepted as a research policy; no foundation selected.  
**Date:** 29 November 2026

**Decision:** All earlier shell, language, framework, foundation and component preferences are revisable when evidence shows a better final HLNA product. Compare complete products and selective component reuse without presuming Tauri, Electron, Rust, Go, Python, Goose or Pan-Agent must win.

**Reason:** The product objective is more important than preserving an earlier technical preference. New research surfaced Sentient as a stronger personal-assistant architecture candidate and Conduit as a serious Tauri/Rust candidate, alongside Personal Jarvis/Dodaios and Monaw.

**Constraints that remain:** local-first defaults; no telemetry/product analytics; user-visible permission controls; deterministic policy outside the model; one primary agent loop, one policy boundary, one canonical memory store and one browser/computer-use strategy; Windows and Linux/CachyOS remain required; screen awareness remains optional/off by default.

**Decision gate:** Compare actual source code, test evidence, licensing obligations, installer size, resource behavior on the target hardware, Windows packaging, Linux packaging and Wayland support. Prefer the best proven product path, not the most familiar stack.


## ADR-014 — Universal capability broker is a hard architectural requirement

**Status:** Accepted.  
**Date:** 29 November 2026

**Decision:** Every action-capable entry point must use one HLNA-owned authorization broker. This includes interactive chat, browser/computer tools, MCP, CLI, scripts, helpers/subagents, scheduled/background jobs, messaging channels and local APIs. Tool visibility or disabled-tool filtering is not authorization. Direct tool dispatch outside the broker is prohibited.

Approvals must bind to the exact tool, normalized arguments, target/resource, user/session and relevant state. Changed arguments or targets require a new decision. Unknown tools and missing policy metadata default to deny. Consequential actions cannot be authorized solely by an LLM judge. Unattended contexts fail closed when a required decision cannot be obtained. Code execution requires a real isolation boundary; process timeouts and working-directory selection are not sandboxes. Local privileged APIs authenticate by default.

**Reason:** Source audits of LaRuche, Pan-Agent and other candidates show that a strong chat approval UI can coexist with alternate MCP/CLI/background paths that bypass it. HLNA must enforce policy at the capability boundary, not only in the chat loop.

**Consequences:** Any candidate foundation must be adapted to this contract before it can be considered safe. This requirement is independent of the selected shell, language or agent runtime.


## ADR-015 — Row-Bot v5.4.0 selected as foundation direction

**Status:** Accepted by user for staged adoption  
**Date:** 30 November 2026

**Decision:** Proceed with Row-Bot v5.4.0 as HLNA's single whole-application foundation direction. LaRuche v1.7.0 remains the fallback only if exact-source review, licensing, security, platform compatibility or focused proof-of-fit reveals a blocking issue. Do not merge multiple whole assistants.

**Scope and conditions:** This is approval to begin controlled adoption work, not approval to ship upstream unchanged. Before importing source, verify the exact release tag and immutable commit, inspect the matching licence and NOTICE files, audit dependencies/models/assets/optional downloads, and record exact paths and modifications in the source reuse register. Then run the focused proof-of-fit. No Row-Bot application source has been copied yet.

**Mandatory HLNA-owned changes:** no telemetry/product analytics; remove upstream CUA Driver; one deterministic universal permission broker; fail-closed OS sandbox for untrusted execution; lazy background service lifecycle; Windows UIA/WGC and KDE Wayland portal adapters; clean-install WebView2 provisioning; resource-aware Low Power/Balanced/Full profiles.

**Reason:** Row-Bot currently offers the best balance of feature breadth and integrated assistant workflows among the reviewed whole-app candidates. The user's priority is a feature-rich final product with controlled runtime overhead, not the smallest installer.

## ADR-016 — HLNA project licence is Apache-2.0

**Status:** Accepted by user  
**Date:** 30 November 2026

**Decision:** Apply Apache-2.0 to HLNA's original project code and documentation, subject to the rights of individual contributors. The full licence text is in the repository root `LICENSE`; the compliance policy is in [LICENSING_POLICY.md](LICENSING_POLICY.md).

**Important boundary:** This does not relicense Row-Bot, its dependencies, bundled assets, models, datasets or optional downloads. Each third-party component retains its own applicable terms. Exact-version licence and NOTICE checks are mandatory before import and redistribution.

**Reason:** Apache-2.0 is permissive, allows commercial use and redistribution under its conditions, and includes an express patent licence. It supports an open-source direction while keeping third-party obligations explicit.

**Next gates before source import:**
1. Verify the exact Row-Bot v5.4.0 tag and immutable commit.
2. Audit the release snapshot's LICENSE, NOTICE, dependency manifests/lockfiles, bundled assets, model weights and optional downloads.
3. Record provenance and notices in [SOURCE_REUSE_REGISTER.md](SOURCE_REUSE_REGISTER.md).
4. Complete the focused Windows proof-of-fit; retain CachyOS/Linux as a required later platform validation.


## ADR-017 — Windows is the active development platform until Linux access returns

**Status:** Accepted  
**Date:** 30 November 2026

**Decision:** All immediate development, setup, builds and proof-of-fit work must use the user's current Windows-only environment. Do not request commands from the unavailable CachyOS machine or assume its previous Node/Rust/Cargo/Ollama setup is present. Keep CachyOS/KDE Wayland as a required future platform, but defer hands-on Linux validation until the user has access to Linux again.

**Reason:** The user has moved to a fresh environment and currently runs Windows only. Making the work depend on an inaccessible OS would stall progress. Windows is also the strongest immediate platform for proving Row-Bot's published installer and fresh-install path.

## ADR-018 — Vendor the foundation into the single HLNA repository after audit

**Status:** Accepted as the intended integration method; exact implementation is a staged gate  
**Date:** 30 November 2026

**Decision:** Keep the pinned Row-Bot Git submodule as an audit-only reference during the source and licence review. Before product implementation, convert the approved upstream snapshot into a versioned Git subtree/vendor directory inside Assistant_v2, preserving upstream provenance and a documented update procedure. Do not leave the production application dependent on a floating external submodule.

**Reason:** Assistant_v2 is the one and only HLNA repository and must contain the application source, modifications, build tooling, installers, tests and release history. A submodule is useful for pinning during review but does not place the actual upstream source in the HLNA repository's own tree. Git subtree provides an auditable way to keep the source in the single repository while retaining a traceable upstream relationship.
