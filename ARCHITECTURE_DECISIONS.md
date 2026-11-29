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
