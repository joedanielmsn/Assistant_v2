# HLNA v3 — Product Vision, Architecture & Execution Plan

**Status:** Proposed master plan; source reuse and integration are not yet complete.  
**Purpose:** Define the product, architecture, reuse strategy, and execution roadmap for HLNA v3.

## 1. Executive summary

HLNA is intended to be a polished, local-first personal AI assistant for Linux (CachyOS first) and Windows. Its personality should be warm, calm, natural, capable, and approachable— inspired by Helena from ARK, not a robotic or pushy command console.

The guiding development principle is **reuse first, integrate second, build only where necessary**. Start from mature working software, reuse complete applications or substantial components when practical, and keep custom HLNA code focused on identity, integration, permissions, OS support, resource management, and gaps. Components must remain replaceable when a materially better option is found.

**Proposed blend**
- **Pan-Agent:** primary foundation candidate for the desktop assistant and agent backend.
- **Personal Jarvis:** feature/workflow donor for specialist agents, missions, skills, memory concepts, voice, and delegation.
- **Nod:** security and computer-use design reference—trust boundaries, approvals, credential handling, and isolation.
- **sherpa-onnx:** candidate offline speech recognition and synthesis engine.
- **Screenpipe:** optional screen-awareness candidate, subject to licensing, privacy, performance, and Wayland review.
- **HLNA-owned layer:** branding, settings, permissions, provider abstraction, process supervision, OS integration, and resource controls.

This is a plan, not a claim that these projects have already been integrated. Every adopted component must pass a source, compatibility, and license audit before code is copied.

## 2. Product vision and priorities

HLNA should provide useful everyday assistance and increasingly complex task execution while remaining understandable, controllable, private, and efficient.

### Experience
- Warm, calm, conversational, and approachable.
- Helpful without excessive enthusiasm, flattery, or pressure.
- Clear about what it is doing; asks for approval when required.
- A polished desktop product rather than a developer tool with a chat box.

### Priorities
1. Dependable final product installable by a non-developer.
2. Local-first operation and local storage by default; cloud is opt-in.
3. Privacy and user control: no telemetry or product analytics.
4. Resource efficiency and minimal always-on services.
5. Useful chat, tools, memory, agents, skills, automation, browser/computer use, and optional voice/screen context.
6. Linux/CachyOS first, Windows also supported.
7. Modular, replaceable subsystems.

HLNA should not become a bundle of overlapping AI apps, a cloud-dependent assistant, a silently acting agent, or a system requiring users to install Node, Go, Python, Rust, or Docker just to run the release.

## 3. Reuse candidates and intended roles

### Pan-Agent — primary foundation candidate
Its Tauri desktop shell and Go backend appear to offer a practical starting point, with an existing agent loop, tools, HTTP API, profiles, schedules, skills, local database functionality, and provider support including Ollama.

**Plan:** Audit the authoritative upstream repository, pin a revision, and retain the working Go backend initially if it fits. Do not rewrite it in Rust for language consistency alone.

**Risks to resolve:** Linux PC control has X11/XWayland limitations and is not full native Wayland support; review local API authentication/security assumptions, packaging, runtime bundling, release provenance, and current maintenance.

### Personal Jarvis — feature and workflow donor
Study its specialist/persistent agents, long-running missions, reusable skills, personal knowledge workflows, task review, voice/wake-word patterns, and delegation.

**Plan:** Reuse separable modules only when their code, license, and dependencies make sense. Do not import the whole Python/Electron application and create a second desktop shell, agent engine, memory store, or permission system. Check the exact license for every revision and file.

### Nod — security and computer-use reference
Adopt design lessons: trusted server-side policy enforcement, untrusted model/browser/tool content, approvals bound to exact action arguments, credentials kept out of prompts and untrusted execution, least privilege, isolation, and action history.

**Plan:** Use as a design reference and evaluate individual components. Do not import the full heavier stack. Its own computer-use, Docker, Wayland, and security-classification limitations must be considered.

### sherpa-onnx — voice candidate
Evaluate for offline speech-to-text, text-to-speech, and voice activity detection. Check model and asset licenses separately from the engine license.

### Screenpipe — optional screen awareness
Consider only as an opt-in feature. Licensing and redistribution terms, Wayland support, privacy, retention, and GPU/CPU impact must be reviewed before adoption.

Required behavior: off by default; explicit opt-in; visible active/paused state; global pause/disable; local retention and deletion controls; configurable capture scope; resource limits; no hidden recording.

### Other projects to study, not automatically integrate
Nekko Agent, Browser Use, Letta, Sentient, NanoBot, and Open WebUI may offer useful ideas. Do not add another agent engine, memory store, or browser automation stack without a clear, evidence-based need. Review licenses carefully, especially for copyleft projects.

## 4. Proposed architecture

```
React + TypeScript — HLNA desktop UI
              |
       Tauri / Rust host
  lifecycle, process supervision, OS
  integration, permissions, secure IPC,
  settings/data paths, resource controls
              |
       HLNA integration API
              |
  Existing agent backend (Pan-Agent/Go
  candidate initially): agent loop, tools,
  skills, tasks, schedules, provider calls
              |
  +-----------+------------+-------------+
  |                        |             |
Model providers       HLNA services    External tools
Ollama                memory           MCP / browser
llama.cpp             permissions     OS integrations
optional cloud        task journal    approved APIs
voice / screen context
```

The exact process boundaries and API must be confirmed during the source audit.

### Desktop and host
Use Tauri + React + TypeScript for the desktop experience. Keep Rust responsible for lifecycle, child-process supervision, OS integration, permission boundaries, controlled IPC, data locations, startup/shutdown, and resource coordination.

### Agent backend
Initially retain Pan-Agent's Go backend if the audit confirms it is stable and adaptable. Keep its agent loop, tool registry, provider calls, profiles, skills, schedules, and task execution behind stable HLNA interfaces.

### Provider abstraction
HLNA owns the provider interface. Ollama is the primary/default local provider; llama.cpp is an optional alternative; cloud providers are optional and explicitly configured. Discover capabilities such as text, vision, tool calling, structured output, and embeddings. Support role-based model routing when useful, but do not require separate models for every role.

### Memory and knowledge
Use one canonical local memory system, initially SQLite with FTS5 where suitable. Separate conversations, user-approved memories, task history, and indexed knowledge. Provide review, correction, export, and deletion controls. Add vector search only if it demonstrably improves retrieval. Personal Jarvis, Nod, Sentient, and Letta can inform workflows, but HLNA must have one canonical store and API.

### Agents, missions, and skills
Keep one main assistant with bounded specialist agents, long-running missions, reusable skills, visible task states, progress, cancellation, and approval gates. Specialist agents do not receive unrestricted permissions merely by being separate agents.

### Browser and computer use
Select **one** primary browser automation engine after comparing Pan-Agent, Nod, and Browser Use. Do not run several competing browser systems. Treat web pages, files, and tool outputs as untrusted. Separate browser actions from OS actions; require approval for sensitive operations; keep credentials outside model context; provide clear pause/stop controls. Test native Wayland, XWayland, and Windows separately and communicate unsupported capabilities honestly.

### Voice and screen awareness
Voice is optional and local-first; evaluate sherpa-onnx, starting with push-to-talk and visible microphone/mute state. Wake-word support is conditional on acceptable resource use.

Screen awareness is optional and off by default. It must be visibly controllable, locally retained, deletable, and resource-conscious.

## 5. Security and permissions

Permissions are a core HLNA-owned subsystem. Use policy decisions inspired by the candidates:

- **Safe:** allowed automatically under a narrow, explicit policy.
- **Monitor:** allowed but recorded and visible.
- **Ask:** pause for user approval.
- **Block:** never perform.

Enforcement must occur outside the LLM. The model cannot grant itself authority. Approvals bind to the exact action and arguments; changed arguments require new approval. Untrusted content cannot authorize actions. Credentials stay out of prompts and untrusted tools. Background agents receive least privilege. Sensitive actions are denied by default until enabled. Users can stop work and inspect an action history. Support undo/recovery only where the underlying operation genuinely permits it.

## 6. Resource and platform strategy

Design for modest hardware, including the planning machine's 16 GB RAM and 4 GB VRAM. Use lazy loading, concurrency limits, idle unloading, minimal always-on services, and no continuous capture by default. Avoid duplicate model servers and heavyweight stacks. Basic chat must continue when optional voice, screen, or automation components are disabled.

### Linux first
Target CachyOS and common Linux desktops. Evaluate AppImage and native packages. Bundle required runtimes so a fresh install does not require development tools. Wayland capability must be tested and documented.

### Windows
Provide a standalone installer with required runtimes bundled or provisioned by the installer.

### Models
The application should install separately from model downloads. First-run setup can guide users through selecting/downloading a compatible local model; downloads must be visible, optional, and cancellable.

Review signing, update, uninstall, backup, and data-retention behavior. Do not silently introduce telemetry or unwanted update services.

## 7. Licensing and source provenance

Before importing code:
1. Identify the authoritative repository and pin an exact commit/tag.
2. Check the license at that revision and for the exact files.
3. Check bundled assets, models, submodules, and transitive dependencies separately.
4. Record source paths, modifications, and integration method (copy, vendor, library, process, API, or protocol).
5. Preserve notices and redistribution obligations.
6. Document update and replacement paths.

Maintain `THIRD_PARTY_NOTICES.md` and a source-reuse register. Screenpipe and AGPL-licensed candidates require a deliberate licensing decision before distribution.

## 8. Execution roadmap

### Stage 0 — Freeze the plan
Keep the repository planning-focused. Add this master plan, a source-reuse map, architecture decision log, risk register, and open decisions. **Exit:** plan is committed and reviewable.

### Stage 1 — Source and compatibility audit
Inspect Pan-Agent's authoritative repository and pin a candidate revision. Map desktop shell, Go backend, APIs, database, tools, providers, packaging, tests, and dependencies. Inspect Personal Jarvis and Nod for separable modules and patterns. Evaluate sherpa-onnx, Screenpipe, and browser candidates. Audit licenses and platform requirements.  
**Deliverables:** `SOURCE_REUSE_MAP.md`, `COMPATIBILITY_AUDIT.md`, `LICENSE_AND_DEPENDENCY_AUDIT.md`, `ARCHITECTURE_DECISIONS.md`.  
**Exit:** every selected component has a defined role, integration method, license status, and replacement path.

### Stage 2 — HLNA foundation and identity
Establish repo structure and pinned upstream references; apply HLNA identity; define UI/host/backend interfaces; data root; process supervision; settings and permission-center foundation; remove/disable telemetry; establish local provider path.  
**Exit:** branded HLNA launches and reaches its local backend.

### Stage 3 — Core assistant and providers
Integrate Ollama, preserve optional llama.cpp, provider capability discovery, conversation persistence, controlled tool dispatch, errors, cancellation, and task status.  
**Exit:** user can install, configure a local model, chat, stop generation, and revisit persisted conversations.

### Stage 4 — Permissions, tools, and tasks
Implement Safe/Monitor/Ask/Block, exact-action approvals, action history, cancellation, tool scopes, low-risk tools, mission states, bounded specialist agents, and skills. Background work uses the same policy engine.  
**Exit:** approved tasks run with clear status, permissions, and history.

### Stage 5 — Memory
Define canonical SQLite schema; separate data categories; add full-text search and user controls; evaluate vector search only if needed.  
**Exit:** relevant saved context can be retrieved and managed transparently.

### Stage 6 — Browser and computer use
Select one engine; define trusted boundaries; isolate where practical; label untrusted content; gate sensitive operations; test Wayland/XWayland/Windows; add pause/stop controls.  
**Exit:** supported tasks work within explicit permissions and documented platform limits.

### Stage 7 — Voice and screen awareness
Evaluate sherpa-onnx; start with push-to-talk; visible mic state; consider wake-word only if efficient. Evaluate screen capture as opt-in with indicators, pause/disable, retention, deletion, and performance benchmarks.  
**Exit:** voice is optional and local; screen awareness is opt-in and controllable.

### Stage 8 — Packaging and release
Bundle required runtimes; build Linux and Windows installers; verify fresh-install behavior; implement upgrade/uninstall/data-retention behavior; local troubleshooting logs; user documentation.  
**Exit:** a non-developer can install and launch on supported fresh systems without development runtimes.

### Stage 9 — Refinement
Improve design, accessibility, personality, voice, model routing, performance, and replace weak components when evidence supports it.  
**Exit:** HLNA meets agreed requirements and is comfortable for everyday use.

## 9. Testing philosophy

Avoid repeating long, low-value test cycles. Prefer mature upstream projects and reuse their checks. Run focused integration checks at boundaries. Prioritize installation, startup, local chat, persistence, permissions, cancellation, critical tools, security-sensitive paths, data migration, and installers. Automate repeatable checks. Do not skip security or release-critical testing. When user action is required, provide one consolidated command batch and explain the expected result.

## 10. Repository documentation layout

```
Assistant_v2/
├── README.md
├── HLNA_v3_MASTER_PLAN.md
├── SOURCE_REUSE_MAP.md
├── COMPATIBILITY_AUDIT.md
├── LICENSE_AND_DEPENDENCY_AUDIT.md
├── ARCHITECTURE_DECISIONS.md
├── SECURITY_AND_PERMISSIONS.md
├── RESOURCE_AND_PERFORMANCE_PLAN.md
├── PLATFORM_AND_INSTALLER_PLAN.md
├── TESTING_STRATEGY.md
├── ROADMAP.md
└── THIRD_PARTY_NOTICES.md
```

For each reused component, record project, authoritative repository, pinned revision, license, exact paths, role, integration method, dependencies, modifications, tests, limitations, and replacement strategy.

## 11. Risks and mitigations

| Risk | Mitigation |
|---|---|
| Pan-Agent does not fit | Audit before committing; retain boundaries and fallback options. |
| Wayland limitations | Treat Wayland as a release requirement; test early and report limits honestly. |
| Duplicate frameworks | One agent engine, memory store, policy engine, and browser engine. |
| License incompatibility | Audit exact revisions, files, models, and dependencies before reuse. |
| Heavy runtime requirements | Bundle only necessary runtimes; avoid making Docker/developer tools mandatory. |
| Weak permission enforcement | Deterministic policy outside the model; exact approvals; least privilege. |
| Screen-capture privacy | Off by default; visible controls; local retention and deletion. |
| Resource pressure | Lazy loading, concurrency limits, idle unloading, performance budgets. |
| Upstream changes | Pin revisions, maintain patches, update deliberately. |
| Testing burden | Focused integration checks and consolidated user actions. |

## 12. Established project preferences

- HLNA v3 is the active product direction; v1/v2 are reference material, not the current implementation target.
- VS Code; guided workflow; assistant should handle most research and implementation.
- Prefer free tools and avoid paid development services.
- Reuse mature open-source projects; minimize custom code.
- Replace components when a substantially better option is found.
- Linux/CachyOS first; Windows also supported.
- Local-first, resource-efficient; Ollama default, llama.cpp optional.
- No telemetry or product analytics.
- Visible settings and permission center.
- Screen awareness must be optional and visibly controllable.
- Fresh-install users should not need development runtimes.
- Minimize unnecessary progress updates and repeated manual testing.
- Do not rewrite a working backend without a compelling reason.

## 13. Open decisions for the audit

1. Exact Pan-Agent revision and authoritative upstream.
2. Retain or replace parts of its desktop shell.
3. Which Pan-Agent subsystems need wrappers or patches.
4. Which Personal Jarvis modules are truly separable.
5. Which Nod patterns/components can be adopted directly.
6. Best single browser engine for required platforms.
7. Practical native Wayland capability boundary.
8. Suitable sherpa-onnx models and licenses.
9. Screenpipe redistribution, privacy, Wayland, and performance suitability.
10. Best first Linux installer format.
11. Minimum useful initial tools and specialist agents.

## 14. Immediate next actions

1. Inspect the current `Assistant_v2` repository and preserve existing work.
2. Inspect Pan-Agent's authoritative source and choose a candidate revision.
3. Create a file-by-file reuse map for backend, desktop, providers, tools, database, and packaging.
4. Audit Personal Jarvis and Nod for reusable code and patterns.
5. Compare browser engines and investigate Wayland constraints early.
6. Audit licenses, models, dependencies, and installers.
7. Record evidence-based architecture decisions.
8. Begin integration only after the smallest viable foundation is selected.

**Do not merge all candidate repositories together.** Establish the smallest working HLNA foundation first, then add capabilities behind clear interfaces.

## 15. Definition of success

HLNA succeeds when a non-developer can install it on supported fresh Linux/Windows systems; local chat and persistence work on modest hardware; tools and agents operate through clear permissions; sensitive actions require approval; platform limitations are honestly communicated; voice and screen awareness are optional; telemetry is absent; users can understand, control, export, and delete their data; and the result feels like one coherent HLNA product.

---

**Guiding principle:** Build the best HLNA product by standing on the strongest existing work, not by rebuilding everything ourselves. Keep the user in control, keep the system efficient, and spend custom development effort only where it creates real HLNA value.
