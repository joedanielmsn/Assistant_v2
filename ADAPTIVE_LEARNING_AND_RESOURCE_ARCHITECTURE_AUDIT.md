# Adaptive Learning and Resource-Aware Architecture Audit

**Date:** 30 November 2026  
**Status:** Research findings and proposed HLNA design constraints; no source code selected or copied.  
**Scope:** Preserve HLNA's full planned capability set while keeping local operation practical on modest hardware, including the known reference laptop (16 GB system RAM, RTX 3050 Laptop 4 GB VRAM, Ryzen 7 8-core/16-thread).

## 1. Executive finding

HLNA should not reduce its feature ambition to achieve lower resource use. It should separate **capability availability** from **continuous resource consumption**.

The target is a feature-complete assistant whose optional subsystems activate only when needed, share common infrastructure, and release resources afterward. One shared agent/model execution service should serve chat, tasks, voice, browser, skills, and bounded specialist work. Optional services may remain installed and configured without keeping expensive models, browsers, capture loops, or multiple agent runtimes active.

Hermes remains an important feature and UX reference, especially for adaptive skills and memory, but should not be presumed to be the foundation.

## 2. New and refreshed candidate findings

### Sentient v3 — strong architecture and adaptive-learning reference; not currently a default foundation choice

**Source:** https://github.com/existence-master/sentient  
**Inspected revision:** `d1029bce1a5a3df029e39b27b4b7fe520bc3a42c`  
**License:** AGPL-3.0-only  
**Status:** v3 alpha; its own README states that signed prebuilt public downloads are still forthcoming.

What is particularly useful:

- One reusable `Agent.run_loop` powers chat, task runs, swarm workers, subagents, proactive reasoning, and voice. This is a strong way to avoid multiple competing agent implementations.
- A single composition root owns services, one SQLite database, one provider interface, and one model-job scheduler. The model scheduler allows one local model job at a time and prioritizes chat.
- Model roles are configurable (primary, fast, planner, executor, embedding, vision, voice), with explicit fallback behavior and per-role context settings.
- The user model represents preferences and traits as evidence-backed insights with confidence and statuses. Contradictions reduce confidence and can create a question for the user. User-confirmed or user-authored insights are protected from automatic rewriting.
- Memory learned solely from external material can be held for review instead of silently becoming trusted user context.
- Nightly dreaming performs bounded memory cleanup: duplicate handling, contradiction review, short-term promotion/expiry, user-model refresh, and a journal.
- Skill evolution proposes reusable skills and repairs for review; changes do not silently overwrite approved skills.
- Watchers can run as small scripts and wake the model only when an event occurs.
- Its architecture explicitly recognizes that smaller local models need help: relevant tool selection, parallel read-only lookups, context/result trimming, deterministic watchers, and fewer unnecessary model calls.
- Stop/pause controls can cancel active work and pause scheduled/proactive/learning services.

Resource and delivery caveats:

- Its own real-machine verification used Windows 11, 15 GB RAM and an RTX 4060 with 8 GB VRAM, using Qwen3 8B for every role. It reports local tool-enabled chat taking roughly 15–45 seconds on that machine; running several engines at once on 8 GB VRAM can push Ollama onto CPU. This is not proof that the same full feature set will be comfortable on HLNA's 4 GB VRAM reference laptop.
- The architecture is broad and includes many integrations, browser, voice, node/device, sandbox, channel, and proactive services. One process does not mean zero idle overhead; service startup and background schedules still need review.
- The dependency set includes LiteLLM, FastAPI, Playwright, MCP, cryptography, document extraction, and optional voice/WhatsApp packages. Packaged engine size and resident memory need measurement.
- Its Windows installer is reported as a per-user install that bundles the Python engine and needs no Python installation, but it is not code-signed in the verification document. macOS/Linux installer claims are not yet verified by the same document.
- AGPL-3.0-only is a major distribution decision. No Sentient code should be copied until HLNA's licence strategy is explicitly settled.

**HLNA use:** study its shared-loop architecture, model-role scheduler, user-model evidence model, review inbox, skill-proposal flow, event-driven watcher design, and cancellation semantics. Do not inherit its whole runtime or its AGPL code by default.

### Thoth — broad feature reference, but likely too dependency-heavy for the lightweight core

**Repository inspected:** https://github.com/tokwalabs/Thoth  
**Inspected revision:** README `73517e88d55e1a774d6c4d1e9254a60573a40383`; architecture `147a8fc529341cad227e1f3bd89ca8bef488e81a`; requirements `98df40cc4f3f1573e06bcacf0b50643c766ee58a`.  
**License file inspected:** Apache-2.0.  
**Provenance note:** the README points release badges and release downloads to `siddsachar/Thoth`; the authoritative upstream/repository relationship must be verified before any reuse.

Useful ideas:

- Broad local-first assistant scope: workflows, messaging, voice, browser, MCP, plugins, knowledge graph, document understanding, and user-facing knowledge controls.
- Its Dream Cycle and knowledge graph offer ideas for memory consolidation, provenance, duplicate control, and relationship-aware recall.
- Context trimming and dynamic tool budgets are useful approaches for keeping smaller context windows practical.
- It has Windows/macOS installers and a Linux user-install path according to its README.

Why it is not currently a lightweight foundation:

- Its requirements include LangChain/LangGraph, FAISS, sentence-transformers, Hugging Face Transformers, PyTorch (CPU wheel), NetworkX, Playwright, multiple provider SDKs, voice, messaging, document, and media packages.
- The knowledge graph uses Qwen3-Embedding-0.6B and FAISS; this may be valuable for a full-feature mode but should not be mandatory for basic chat or memory.
- A large Python dependency graph and CPU ML stack are likely to increase installer size, startup work, and memory footprint. No reliable idle-RAM or full-install benchmark was established in this pass.
- It should be treated as a feature/design reference until the canonical source and actual packaged resource profile are confirmed.

**HLNA use:** borrow concepts selectively; do not adopt its dependency stack as the default runtime.

### Nova — unusually clear correction-learning example; unsuitable hardware profile

**Source:** https://github.com/HeliosNova/nova  
**Inspected revision:** `62ccf63b153c36f318cd54f63e792d6be1aceaa2`  
**License:** AGPL-3.0.

Nova demonstrates a measurable retrieval-based learning loop: a correction is detected, stored as a lesson, connected to a temporal knowledge-graph fact, and retrieved in later relevant conversations. Its README explicitly reports that experimental small-data fine-tuning did not beat the base model, so the active learning approach is memory/retrieval rather than weight changes.

However, its documented setup requires Docker, NVIDIA Container Toolkit, and a 20 GB+ VRAM GPU, with 9B/27B-class models. It is not a runtime candidate for HLNA's reference laptop. It is useful as a design reference for correction-to-lesson learning and for the principle that durable memory can outperform fine-tuning for personal facts.

### Gecko — not a fit for the reference laptop

**Source:** https://github.com/openclawster/gecko  
**Inspected revision:** `8d92e5481d5efd37816de5e0466397ef9b3b883c`  
**License:** MIT (README).

Gecko describes itself as lightweight, but its documented bundled 4.2 GB quantized model requires 8 GB+ VRAM. It also expects Python 3.10+ and a dependency installation. The hardware requirement excludes the known 4 GB VRAM reference laptop. No code-reuse recommendation at this stage.

## 3. HLNA adaptive-learning design

Adaptive learning should be implemented as several low-cost mechanisms, not as a continuously running self-improvement agent.

### 3.1 Evidence-backed user model

Store preferences, communication style, goals, routines, and stable context as structured records with:

- Statement, category, source/provenance, evidence references, confidence, timestamp, and status.
- Distinction between user-authored/confirmed information and model-inferred suggestions.
- Contradiction handling that lowers confidence or asks the user rather than silently overwriting confirmed information.
- Inspect, correct, confirm, retire, export, and delete controls.
- A compact context projection injected only when relevant to the current task.

A model may propose a new insight, but deterministic code validates the schema, provenance, scope, and status transition.

### 3.2 Correction-to-lesson pipeline

When the user corrects an answer or workflow:

1. Detect likely correction using deterministic patterns first.
2. Ask a small local model to structure the lesson only when necessary.
3. Save a candidate lesson with source, context, and confidence.
4. Prefer direct user confirmation for ambiguous or consequential preferences.
5. Retrieve the lesson only for semantically or textually relevant future requests.
6. Let the user inspect, amend, or remove it.

No fine-tuning is required for ordinary personal learning. Avoid storing every conversational statement as a permanent fact.

### 3.3 Workflow and skill learning

After a task succeeds repeatedly, HLNA can propose a reusable procedure containing steps, inputs, preconditions, expected outputs, tool requirements, and permission requirements.

- Prefer deterministic replay for stable, bounded steps.
- Use the model to interpret intent, adapt parameters, and recover from exceptions.
- Record success/failure evidence.
- Propose repairs as diffs; never silently rewrite an approved skill.
- A skill never grants itself additional permissions.

### 3.4 Memory storage and retrieval

Start with one SQLite database and FTS5. Keep facts, user insights, episodic summaries, task history, and skills logically separate but accessible through one memory API.

Add a local embedding model only if an evaluation demonstrates meaningful improvement over FTS5 for actual HLNA queries. Embeddings must be optional and lazily initialized; they must not be a prerequisite for chat, explicit memory, or basic search.

### 3.5 Consolidation

Do not copy a heavyweight nightly dream process wholesale.

Preferred order:
- Deterministic duplicate detection and expiry during normal database maintenance.
- Event-triggered consolidation after meaningful activity or when the app is idle.
- Small bounded model calls only for ambiguous merges/contradictions.
- Optional scheduled deep maintenance, disabled or conservative by default.
- No background model work while the user is actively chatting, gaming, on battery constraints, or has paused background activity.

## 4. Resource-aware runtime architecture

### 4.1 Shared runtime

One agent loop and one provider/model scheduler should serve all assistant surfaces. Specialist agents are bounded jobs on the same engine, not separately resident runtimes.

- One local inference process/model by default.
- Do not load a separate model per feature.
- Serialize local inference by default on low-VRAM systems; allow limited parallelism only after measurement.
- Use explicit model roles only where there is a demonstrated benefit. Start with primary + optional lightweight fast role; planner/executor/vision/embedding roles can reuse the same model or remain unconfigured.
- Do not silently load a second model because a feature is opened.

### 4.2 Capability lifecycle

Every optional capability has lifecycle states: unavailable, installed, stopped, starting, active, stopping, and error.

- Browser: reuse one controlled browser session; close it when idle according to user settings.
- Voice: load speech models only when voice is enabled/used; push-to-talk first; wake word optional and separately budgeted.
- Screen awareness: off by default; capture only user-selected targets and only when active. Use OCR/selective snapshots before expensive vision-model calls.
- Computer control: activate only for an approved task and close the OS session at completion.
- MCP/plugins: start a server only when an enabled tool is needed; enforce timeouts and process limits.
- Messaging: event-driven connections; no unnecessary local model work until a message needs handling.
- Schedulers/watchers: deterministic scripts or OS timers should detect events; wake the model only when a meaningful event occurs.
- Subagents: use the same model scheduler, strict concurrency caps, and bounded context/time budgets.

### 4.3 Resource policy

Implement a central resource coordinator that can inspect available RAM/VRAM, model state, foreground activity, battery/power state where supported, and user-configured limits.

It should be able to:
- Defer or pause background jobs while foreground chat or a high-load application is active.
- Limit local inference concurrency and optional process count.
- Avoid loading vision/embedding/STT/TTS models unless requested.
- Unload idle models when practical, with configurable retention to avoid repeated load churn.
- Expose current resource use and active components in a transparent status panel.
- Provide a low-resource mode that disables optional background work without removing features.

Do not promise automatic game detection or perfect VRAM estimates until platform-specific implementations are proven. Provide a manual gaming/high-performance pause switch as a reliable fallback.

## 5. Hardware-fit evaluation

The known reference machine is 16 GB system RAM and 4 GB laptop VRAM. Candidate projects tested on 8 GB VRAM are not evidence of equivalent performance on this machine.

Before choosing a foundation, request or obtain reproducible measurements for:
- Clean idle RAM and CPU with no model loaded.
- Idle RAM with the app open and local inference backend stopped.
- Model load peak RAM/VRAM and steady-state VRAM.
- First-token latency and tool-call reliability on the user's small quantized model.
- Browser, voice, screen, and memory retrieval when each is activated separately.
- Concurrent load during a representative foreground task.
- Resource release after each optional feature stops.
- Installer size and installed disk footprint, separately from model downloads.

The first useful release must remain usable with one small local model and no embedding, vision, STT, or TTS model loaded.

## 6. Revised candidate roles

| Candidate | Role in HLNA research | Decision |
|---|---|---|
| Hermes Agent | Feature and adaptive-skill reference | Do not adopt whole runtime without a proven resource case |
| Sentient v3 | Shared-loop, model scheduler, user model, skill evolution and watcher reference | Strong design reference; alpha, AGPL-3.0-only, 8 GB VRAM verification baseline |
| Thoth | Broad feature and knowledge-graph reference | Selective concepts only until resource profile and canonical source are verified |
| Nova | Correction-to-lesson learning reference | Not hardware-fit; AGPL-3.0 |
| Gecko | Minimal local assistant concept | Not hardware-fit at documented 8 GB VRAM requirement |
| LaRuche / Pan-Agent / other whole-app candidates | Still under foundation comparison | Must be scored against the same feature and resource criteria |

## 7. Updated decision criteria

Resource efficiency is a hard architectural gate, not a tie-breaker. Evaluate both **feature completeness** and **resource cost when idle and active**.

A candidate should not score well merely because it offers many features. It must also show:
- A shared execution/model path rather than duplicate agent engines.
- Optional and lazy capability activation.
- No unnecessary always-on local inference.
- Bounded background work and clear pause/stop semantics.
- A small-model tool-use strategy.
- A credible Windows fresh-install package.
- A realistic route to CachyOS/KDE Wayland.
- An acceptable licence and manageable upstream maintenance burden.

## 8. Current recommendation

Keep the complete HLNA feature vision. Do not cut voice, screen awareness, computer control, browser automation, memory, adaptive learning, MCP, agents, tasks, messaging, integrations, or scheduling solely to reduce idle resource use.

The preferred design direction is a **single shared assistant runtime with an HLNA-owned resource coordinator, memory/learning layer, and permission broker**, plus optional capability workers that start only when needed. Select the foundation only after the same small-model and resource-fit criteria have been applied consistently to the shortlist.

**No foundation is selected. No candidate code has been copied or integrated.**

## 9. Lightweight Go agent runtimes — new candidate expansion

### Clawlet

**Source:** https://github.com/mosaxiv/clawlet  
**Inspected revision:** README `5ee9830771d32ba0996d667b053ff5caefa265a5`; `go.mod` `5b6eab46bd8dfd604206ed18dc5e0aa88fce3613`.  
**License:** MIT.

Clawlet is a promising lightweight runtime reference because it combines a static Go binary, SQLite/sqlite-vec, local Ollama-compatible provider support, optional semantic memory search, messaging channels, cron, MCP, and multimodal input. Its README explicitly keeps semantic indexing disabled by default; ordinary memory files and context continue to work without the embedding subsystem. That is a useful example of optional intelligence features not being mandatory for basic operation.

Its documented security defaults include workspace-scoped filesystem tools, localhost-only gateway binding, and command filtering. These are useful starting points, but a README security checklist is not a source-level assurance. The exact exec/MCP authorization routes, default tool exposure, approval semantics, path handling, and Windows packaging still require inspection. It has no evidence yet of a complete desktop assistant UI, Windows UIA/WGC, KDE Wayland control, or an HLNA-grade central approval broker.

**HLNA role:** high-priority candidate for a lightweight agent-loop/tool/memory donor or a proof-of-fit runtime. Do not adopt unchanged until source-level permission and process lifecycle audits are complete.

### Picobot

**Source:** https://github.com/louisho5/picobot  
**Inspected revision:** README `ca68b2166aba48b4cc6a4eb8932c0f9c9f60a02e`; `go.mod` `e904bb418cc1c32d5c7cd6bd4ee61937820a8aea`.  
**License:** MIT.

Picobot documents a roughly 9 MB single Go binary, roughly 10 MB idle RAM, an OpenAI-compatible provider (including Ollama), 16 built-in tools, MCP, memory, skills, cron/heartbeat, and several messaging channels. The claimed footprint is attractive for an always-available coordinator and illustrates that the orchestration layer can be far smaller than a Python-heavy assistant framework.

However, those figures are project-reported, not independently reproduced on HLNA's target Windows laptop. The project exposes powerful host tools, has no native desktop experience, and public security reports identify weaknesses in its command and filesystem restrictions. It must not be treated as a safe drop-in execution runtime. Its 60-second default heartbeat is also a reminder that even a tiny process should avoid needless polling where event-driven scheduling is possible.

**HLNA role:** lightweight implementation reference only; not a security foundation or complete desktop base.

### PicoClaw

**Source:** https://github.com/sipeed/picoclaw  
**Inspected revision:** README `a351c98d69337febd6d43d552fe1d14071c90532`; MIT license file inspected.

PicoClaw is a Go-based, multi-architecture agent with providers, channels, MCP, vision, model routing, and sub-agent coordination. Its README itself warns that the project is in early rapid development, may have unresolved security issues, and should not be deployed in production before v1.0; it also notes recent changes have increased core memory claims from under 10 MB to roughly 10–20 MB. This is useful evidence that low idle footprint and broad capability are possible in a compact runtime, but not evidence of production readiness.

**HLNA role:** monitor as an architecture/optimization reference; do not adopt before a mature security and release track.

## 10. Updated lightweight-runtime conclusion

The new Go candidates suggest that the always-available orchestration/control plane can be very small. The model itself, browser, speech models, vision models, and optional automation workers dominate the resource budget far more than a compact event loop or SQLite store.

This supports a split-cost design:
- Keep the HLNA core, settings, database, scheduler, provider adapter, and event bus lightweight and resident.
- Start expensive model/feature workers only for the active task.
- Use a single inference backend and bounded scheduler.
- Keep semantic embeddings, voice, vision, browser, screen capture, and specialist workers optional.
- Make capability and permission contracts independent of the runtime language, so a small Go or Rust worker can be replaced without changing HLNA's product layer.

Clawlet now deserves a focused source audit as a lightweight runtime donor. Picobot and PicoClaw are references rather than adoption candidates until their security and maturity concerns are resolved. These findings do not change the current foundation decision: no foundation selected and no source copied.

## 11. Row-Bot (formerly Thoth) — strongest adaptive-learning reference found so far

**Canonical source:** https://github.com/siddsachar/row-bot  
**Inspected revision:** `4f21d4d6d18726c001ee60f3ee96d3b4f75a803a` (learning implementation and architecture files).  
**License:** Apache-2.0 (official repository license inspected).  
**Product identity:** The official repository README explicitly identifies Row-Bot as the renamed successor to Thoth. The earlier `tokwalabs/Thoth` README is not the canonical current source; future audits should use `siddsachar/row-bot`.

### Why it matters

Row-Bot's Learning subsystem is the most directly relevant implementation reference found in this pass. It learns from corrections, stopped replies, retries, declined actions, and failed steps. In quiet hours it groups evidence by type of work, diagnoses a bounded number of issues, drafts a lesson, a way of working, or a skill create/patch, and tests each proposed change on held-out work before offering it.

Notable safeguards and efficiency controls documented and reflected in source:

- Learning runs during quiet hours and yields when Row-Bot is in use.
- A monthly model-token budget bounds diagnosis and testing; the UI exposes spend, pause/resume, and delete-learning-data controls.
- Diagnosis uses the default model at the lowest effort and is bounded to at most six issues per night, with a limited evidence window and small excerpts.
- The pipeline requires evidence from the user's own feedback; tool/web-only evidence cannot make a change eligible for automatic use.
- It tests the same tasks with and without a change, on held-out work, with repeated runs and a small regression set for other work types.
- The default is Ask me first. An optional automatic mode can apply a change that passes, but every change remains undoable.
- Learning is structurally forbidden from changing approvals, tools, permissions, spending, or who can reach the assistant.
- Lesson, skill, and behavior changes are separate types and have their own storage and review paths.
- Experimental changes to the learning method itself are compared against the current method using fresh problems and equal budgets; a tie keeps the current method.
- The learning record uses strict versioned data contracts and redacts secrets before capture.

The design is much stronger than simply asking an LLM to rewrite its own instructions. It treats learning as an auditable improvement experiment with provenance, held-out evaluation, budget controls, review, and rollback.

### Resource and product-fit caveats

- The official README reports Windows installer size around 430 MB and Linux tarball around 820 MB. These are download sizes, not RAM/VRAM benchmarks.
- The locked Python dependency export is very large and includes LangChain/LangGraph, FAISS, sentence-transformers, PyTorch-related packages, Transformers/Hugging Face, browser automation, document processing, voice, and media libraries. This is a substantial packaging/dependency surface.
- No trustworthy idle-RAM or 4 GB VRAM performance benchmark was established in this pass. Do not claim it is proven too heavy or proven efficient on HLNA's reference laptop.
- Linux is described as browser-first; native window/tray requires desktop libraries, and the README only lists native Computer Use on Windows and macOS. CachyOS/KDE Wayland suitability is not established.
- Its optional personal-model training is not needed for HLNA's initial adaptive-learning feature. Row-Bot's own learning loop is retrieval/procedure/skill based and does not require model fine-tuning for ordinary corrections.

**HLNA role:** top-tier adaptive-learning and evaluation reference; broad feature reference; conditional whole-app candidate only after runtime/resource and Linux/Wayland fit are measured. Do not adopt its full dependency stack merely to obtain its learning design.

### What HLNA should borrow conceptually

1. Capture corrections and failures as structured, provenance-bearing signals.
2. Group evidence by task/work type, and avoid turning every chat into a learning event.
3. Draft lessons and skill diffs only after enough evidence exists.
4. Evaluate proposed changes on held-out tasks before offering them.
5. Bound all learning work by idle windows, low-effort model calls, per-night limits, and a monthly budget.
6. Make Ask me first the default; provide a one-step undo.
7. Keep learning unable to modify the permission system, tool registry, spending limits, or external access policy.

For HLNA's small local model, begin with simpler correction-to-lesson and successful-workflow capture. Add held-out testing gradually and only where it demonstrates enough benefit to justify the extra inference cost.
