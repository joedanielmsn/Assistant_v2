# Integration Effort & Licensing Matrix

**Status:** Comparative planning; no foundation selected  
**Updated:** 29 November 2026  
**Optimization:** Runtime performance and capability first; installer size secondary

## 1. Executive finding

The research now supports a clear engineering rule: **do not combine multiple complete assistant applications as peers**. Choose one runtime/application as the product foundation, then reuse carefully selected libraries and patterns around it. Combining LaRuche + Sentient + Conduit as three running systems would duplicate agent loops, stores, providers, schedulers, permission models and process supervision. It would increase maintenance and create competing sources of truth.

The best hybrid is therefore:
- one assistant runtime and its data model;
- one HLNA-owned deterministic capability broker;
- one common typed action schema;
- OS-specific adapters (Windows UIA/WGC; Linux portal/AT-SPI);
- optional, isolated specialist runtimes;
- reusable libraries for voice, embeddings, browser and inference where they genuinely improve the chosen core.

No candidate has yet been benchmarked on the target machine. Runtime performance cannot be inferred from Rust vs Go vs Python vs Electron alone.

## 2. Qualitative comparison

Ratings describe source-level fit and required work, not measured performance.

| Candidate | Existing assistant completeness | Desktop/runtime architecture | Security work for HLNA | Platform/packaging fit | License |
|---|---|---|---|---|---|
| LaRuche | High: memory, skills, voice, browser/computer tools, channels, schedules, multi-agent | Tauri + Rust node; two native processes | **High**: replace LLM-as-authorizer and permissive defaults; default-deny unknown tools; real sandbox; unify MCP/voice/schedule paths | Windows/Linux packages exist; native KDE Wayland adapter needs replacement | MPL-2.0 |
| Sentient v3 | High: memory, tasks, skills, browser, voice, proactivity, channels, subagents | Electron + frozen Python engine | **Medium-high**: strong broker, but force genuine sandbox or disable code execution; validate all integrations | Windows installer builds but unsigned; Linux packaging not yet verified | AGPL-3.0-only |
| Conduit | Medium for workspace, low for full personal assistant | Tauri + Rust process, optional connector runtimes | **Low-medium within its workflow/MCP domain**; still needs general assistant broker and broader OS adapters | Windows/Linux desktop packages; no native Wayland desktop-control implementation | AGPL-3.0-only |
| Pan-Agent | Medium-high: chat, tools, memory/RAG, channels, recoverability | Tauri + Go sidecar | **High**: approval gate coverage/default-deny and bot bypasses need replacement; code execution isolation | Windows/Linux packages; Linux desktop control is X11-focused | MIT |
| JARVIS | High on Windows: voice, PC control, browser, workflows, providers | Tauri + Python FastAPI + Windows agent | **Medium-high**: fix keyboard/browser capability gaps and robust command authorization; keep sandbox | Windows-first but manual prerequisites/no installer; Linux not supported | MIT |
| Operance | Low as a complete assistant; strong typed action core | Rust action engine + Linux KDE adapter | **Medium**: correct MCP self-confirm path and enforce human-origin approval | KDE Wayland focus; Windows provider is not mature | MIT |
| Touri | Specialist coding-agent workspace | Tauri + Rust + Bun/agent runtimes | **Medium**: strong file-grant/workspace patterns; container boundary needs validation | Linux containers, Windows/platform parity still needs proof | Apache-2.0 |

## 3. Candidate route cost analysis

### Route A — adapt LaRuche as the whole-app base

**Keep:** Rust agent loop, memory, skills, voice, browser, provider profiles, channels, schedules, node, Tauri shell, built-in tools and existing packaging.

**Replace or harden:**
- authorization/approval decision core;
- LLM judge must never approve;
- unknown tools/actions default deny;
- autonomous no-human approval must deny or pause;
- exact-action argument-bound approvals rather than broad pattern grants for high-risk actions;
- all tool entry points (chat, tool_call, scripts, browser, MCP, channels, voice, schedules, agents) share one broker;
- OS sandbox for code/shell; no silent host-process fallback;
- local API auth from first boot, even before account setup;
- native Wayland adapter with portal integration.

**Effort profile:** high security refactor, low-to-medium feature reconstruction, medium desktop integration. Existing functionality and distribution reduce product-building effort, but the security work is foundational and cannot be skipped.

**Why it remains viable:** it is already a full Rust/Tauri personal assistant with mature breadth and Windows/Linux release packaging. MPL-2.0 is more flexible for a mixed-license application than AGPL, though MPL-covered files and notices must be handled correctly.

### Route B — adapt Sentient v3 as the whole-app base

**Keep:** common approval broker, task/origin policy, untrusted-content outbound reapproval, memory, voice, proactivity, skills, channels, subagents, provider abstraction, Electron UI and frozen Python engine.

**Replace or harden:**
- default code backend must not fall back to an ordinary user process;
- swarm workers must be read-only by default, with side effects returned to the attended broker;
- validate task plan approval against the exact runtime tool/argument calls;
- force a real OS/container sandbox, or disable untrusted code execution until one exists;
- validate sandbox policy and resource limits on Windows and Linux;
- validate Linux desktop packaging and startup/shutdown;
- add the OS-native desktop action broker/adapters;
- tune background services and Electron renderer for the target hardware.

**Effort profile:** medium broker work, high sandbox/packaging work, medium desktop adapter work, low-to-medium feature reconstruction.

**Why it remains viable:** its approval architecture is the strongest inspected candidate and its voice/memory/task systems are already integrated. Installer size is no longer a concern. Main risks are alpha maturity, Electron + Python runtime behavior, AGPL licensing, and lack of verified Linux releases.

### Route C — use Conduit as the desktop/security base and add assistant runtime

**Keep:** Rust-owned trust boundary, key storage, SQLite, typed action and connector consent, workflow approval sets, Windows workflow confinement, artifact isolation and Tauri shell.

**Add:** personal-assistant runtime, persistent personal memory, voice, broader tools, channels, proactive routines, desktop control and richer skills.

**Effort profile:** high feature integration and data-model work, medium OS-adapter work, low-to-medium permission work in Conduit's existing domain.

**Why it remains viable:** strong security boundary and native desktop process model. But it is the most work to turn into the complete assistant envisioned for HLNA. AGPL applies to direct derivative reuse.

### Route D — use Pan-Agent or JARVIS as the permissive-license base

**Keep:** MIT codebase, Tauri shell, local service, useful tools, and selected integrations.

**Replace or add:** robust capability broker, full action coverage, security sandbox, memory/voice/skills breadth, native Wayland adapter and fresh-install experience.

**Effort profile:** high security and feature work. MIT licensing is attractive, but the current products leave more of HLNA's desired architecture to build.

### Route E — multi-application hybrid

**Avoid** running or deeply merging several full assistant runtimes. It duplicates:
- conversation and memory stores;
- model/provider clients and queues;
- tool registries and permission systems;
- task schedulers and background services;
- browser sessions and desktop-control processes;
- UI state and user settings.

If a specialist component is substantially better, integrate it behind a narrow process/API boundary with one owner for lifecycle and permissions. Examples: optional coding-agent container, a voice engine, a native Wayland portal adapter, or a messaging gateway. Do not let a second runtime create its own authorization decision.

## 4. License and distribution implications

| License | Current candidates | Practical consequence |
|---|---|---|
| MIT | Pan-Agent, JARVIS, Operance, Microsoft WinApp CLI | Permissive reuse; retain copyright/license notices. |
| Apache-2.0 | Touri | Permissive reuse with notice and patent terms. |
| MIT OR Apache-2.0 | lamco-portal | Permissive choice for the Linux Wayland adapter. |
| MPL-2.0 | LaRuche | File-level copyleft; modified MPL-covered files have source-availability obligations when distributed. Other independent files can remain under other terms if the boundaries and notices are respected. |
| AGPL-3.0-only | Sentient, Conduit | Strong copyleft; distributing a combined/modified program may require source under AGPL. Network-use provisions also matter for hosted modifications. Obtain license review before copying or linking code into HLNA. |

The user's preferred HLNA distribution license has not been specified. Therefore, do not copy AGPL source into HLNA until this is decided. We can still study behavior and implement an independently designed equivalent, but should not copy protected implementation code. LaRuche's MPL terms also need a source-notice and modified-file compliance plan.

## 5. Preliminary engineering preference

Based on current evidence, keep two serious whole-app routes alive:

1. **LaRuche + replacement HLNA security core + native Wayland adapter.** Best existing Rust/Tauri personal-assistant breadth and packaged Windows/Linux starting point. It is only viable if the security refactor is treated as mandatory and completed before enabling powerful tools.
2. **Sentient + safe sandbox + desktop adapters.** Best existing approval/task/untrusted-content architecture. Its alpha and sandbox fallback are serious, but its security architecture may require less conceptual redesign than LaRuche's. It is only viable if code execution is disabled until real isolation works and Linux packaging is verified.

Conduit remains the leading security-shell reference, not the leading full-app base. Pan-Agent/JARVIS remain permissive-license alternatives but need more feature/security work.

This is not yet a final recommendation. The next step is to inspect the exact amount of security-core coupling in LaRuche and Sentient, enumerate the integration seams, review AGPL/MPL implications, and compare total work. Do not select based on feature count or installer size alone.

## 6. Decision gates before implementation

No foundation should be selected until:
- HLNA's intended source/distribution license is decided;
- the candidate can default-deny unknown actions and require human-origin approval;
- untrusted code cannot execute on the host by fallback;
- all tool entry points use one broker;
- Windows UIA and KDE Wayland portal adapter plans are proven;
- runtime benchmark protocol is run on Windows and later CachyOS;
- clean-install packaging and update/recovery paths are verified;
- the maintenance burden of a fork is compared against the hybrid integration burden.

Assistant_v2 is the single HLNA repository. These gates must be satisfied and the user must approve the foundation before implementation begins in this same repository.


### Sentient desktop-control scope correction (29 Nov 2026)

Sentient's desktop node supports screen.capture with camera_requires_approval=true by default, but it is not a general mouse/keyboard automation layer in the inspected source. Its browser automation is separate. A Sentient-based HLNA therefore still needs native OS interaction adapters (Windows UIA/WGC and KDE Wayland portal) to match the full computer-control scope of LaRuche/JARVIS. Add this to Route B's desktop integration work; it is bounded but real.


### Sentient swarm exception — approval architecture is not yet universal

A later source pass found that swarm tasks explicitly skip approval and start processing immediately. Swarm workers call the common loop with use_approvals=false; select_tools() includes every non-disabled tool from the plugins chosen by the generated worker plan and does not filter by risk; no worker policy callback is supplied. Origin/untrusted-content rules still apply, but ordinary per-action approvals do not. This is a critical gap for HLNA. If Sentient is used, swarm workers must be read-only by default, and any side-effectful action must return to an attended loop for exact-action approval. Regular tasks also use use_approvals=false because the user approves the plan; this is broader consent than per-call approval and needs a plan-to-runtime-call binding audit.


### Arapuca changes the sandbox integration estimate

Arapuca is a promising Apache-2.0 Rust sandbox with Linux and Windows implementations plus a C ABI. It could replace the Docker-only/unsandboxed process problem in either leading route:
- LaRuche can integrate it directly from Rust, but its approval core, MCP and autonomous execution paths still need replacement.
- Sentient can call it through C ABI or a narrow Rust helper; its primary approval architecture still needs the swarm fix, and it still needs native desktop control.
Arapuca does not authorize actions; it only confines a child process. The deterministic HLNA broker must decide whether code may run and construct the sandbox profile. The profile must be host-defined, never model-controlled. The new project is not yet production-proven, especially on Windows AppContainer; treat it as a validation candidate.


### Updated approval-route and sandbox findings — 29 November 2026

The detailed call-path findings are now recorded in [UNATTENDED_EXECUTION_AND_APPROVAL_AUDIT.md](UNATTENDED_EXECUTION_AND_APPROVAL_AUDIT.md).

- LaRuche's Ask-to-Allow conversion for tools classified Safe and its direct MCP/CLI registry dispatch mean the current permission layer is not a universal broker.
- Sentient's regular task runs treat plan approval as approval for execution, so HLNA must bind the approved plan to the actual tools, targets and action classes. Swarm is a more serious exception: task-service documentation says swarm skips approval; workers run with `use_approvals=False`, and planner-selected plugins are not risk-filtered. Subagents do have a dedicated policy callback that blocks effective send/exec and tools needing approval; proactive work uses an unprompted origin restricted to lookups/internal changes. These paths still need consolidation under the HLNA broker.
- Arapuca's Windows source always engages AppContainer and uses Job Objects, explicit inherited handles and process mitigations. However, the inspected Windows tests are primarily quoting/environment unit tests, not end-to-end isolation tests. A parent crash should kill child processes via Job Object close, but DACL and AppContainer profile cleanup relies on parent-side cleanup and may leave stale ACL/profile state. Validate crash recovery and ACL concurrency before adoption; see `SANDBOX_RUNTIME_RESEARCH.md`.

Updated route ranking remains conditional: LaRuche has stronger Rust/Tauri product fit but requires a security-core replacement; Sentient has stronger attended approval design but requires unattended-path fixes, safe sandboxing, AGPL acceptance and Windows/Linux packaging validation. No foundation is selected.
