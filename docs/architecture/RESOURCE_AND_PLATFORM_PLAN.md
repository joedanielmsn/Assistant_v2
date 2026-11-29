# HLNA Resource and Platform Plan

> **Current environment (30 November 2026):** The user is working from a fresh Windows-only environment and cannot access the previous CachyOS system. All immediate development and validation must run on Windows. Linux/CachyOS remains a required future target, but hands-on validation is deferred until a Linux machine is available.

# HLNA — Resource, Platform, and Installer Plan

## 1. Design target

Use a modest laptop as a real design constraint: 16 GB system RAM, 4 GB dedicated VRAM, a mobile CPU/GPU, and hybrid graphics. HLNA should remain useful when optional features are disabled and should not assume a workstation-class GPU.

## 2. Resource principles

- Preserve the complete capability vision. Resource profiles control concurrency, background work and activation, not whether a feature exists.
- Offer Low Power, Balanced and Full profiles, plus an automatic profile selected from available RAM/VRAM, CPU capacity, battery and current system load.
- Low Power: one model request at a time, one active agent, no automatic reflection, FTS-first memory, optional features only on explicit use, and no background model warm-up.
- Balanced: bounded specialist delegation, on-demand embeddings, scheduled reflection only in quiet windows, and one shared browser/voice runtime where practical.
- Full: allow greater concurrency and optional background services only when the hardware budget supports them.
- Users can override the profile; changes must be visible and reversible.
- Keep idle background processes minimal.
- Load models and optional subsystems only when needed.
- Limit simultaneous model requests and specialist agents.
- Unload idle models when safe and supported.
- Avoid running duplicate model servers.
- Bound tool execution time, memory, and child processes.
- Prioritize the foreground conversation and user interaction.
- Pause or reduce optional screen/voice/indexing work under high system load.
- Make expensive features independently disableable.
- Show meaningful resource use in settings/activity rather than promising zero impact.

## 3. Capability activation matrix

The full feature set remains available. The resource policy decides when a component starts, how much work it may do, and when it yields or stops.

| Capability | Default activation | Low-resource behavior |
|---|---|---|
| Chat and primary agent | Available while HLNA is open | One model request at a time; one active agent |
| Model provider | One shared local runtime | Reuse Ollama/llama.cpp; no duplicate servers; queue requests |
| Memory | SQLite + FTS5 available | No always-running vector database; semantic embeddings load only when needed |
| Adaptive learning capture | Cheap structured event capture, user-controlled | No LLM call per event; separate local store; redact and scope records |
| Learning reflection and skill proposals | Manual or configured quiet window | Stop when user returns; small shared model; bounded issue count and compute budget |
| Skill evaluation | Only for proposed changes | Run in a throwaway workspace/process; no permissions or security policy changes |
| Personal-model fine-tuning | Off by default | Advanced opt-in only; do not assume local training fits 4 GB VRAM |
| Browser automation | Start on first browser task | Reuse one browser; close or suspend after inactivity |
| Computer control | Explicit user-started session | Selected window/app; visible active state; immediate Stop |
| Screen awareness | Off by default | User-selected target, low-rate capture, OCR before vision model, never LLM-analyse every frame |
| Voice | Push-to-talk/on-demand | Load STT/TTS only for session; unload after; no wake-word listener by default |
| MCP servers | Only user-enabled servers | Start lazily; default-untrusted; per-tool broker approval |
| Messaging channels | Only user-connected channels | Prefer webhooks/push over polling; no duplicate channel gateway |
| Specialist agents | Only when task benefits | Sequential by default; one child in Low Power; bounded parallelism in higher profiles |
| Schedules and routines | Only user-created schedules | Event-driven wakeups; no tight polling; unattended actions still pass broker |
| Shell/code execution | Explicit Developer capability | No host shell by default; sandbox required; fail closed if isolation unavailable |

## 4. Shared resource arbitration

All capabilities should request resources from one HLNA resource manager rather than independently deciding to start expensive work.

- Foreground chat and explicit user actions have priority over background work.
- GPU-intensive work is serialized by default: local inference, speech models, embeddings and learning reflection share one queue/lease.
- Background work yields immediately when a foreground interaction starts.
- A running local model is reused; a second model is not loaded merely because a feature has a separate role.
- Browser, screen capture, audio and specialist-agent processes have explicit start/stop lifecycles and release resources after inactivity.
- Resource pressure can reduce concurrency, pause background reflection, defer indexing and lower capture frequency without removing the feature from the product.
- A fullscreen game or high-load foreground application can trigger a visible low-impact mode; it must not silently change privacy permissions.
- Record per-component process/RSS/CPU/VRAM and wakeup data so the user can see which capability is consuming resources.

## 3. Gaming and foreground workloads

Screen capture, continuous transcription, embeddings, and multiple agents can compete for CPU, memory, GPU, and disk. They must not be permanently active by default.

Provide:
- A global low-resource mode.
- Per-feature enable/disable controls.
- Concurrency limits.
- Optional pause-on-fullscreen-game behavior if reliable and privacy-preserving.
- Clear indication when a background task is using resources.
- A safe way to stop optional services.

Do not claim that a feature has no gaming impact without measurement on representative hardware.

## 4. Model management

Ollama remains the preferred local provider. HLNA should detect a reachable Ollama service, explain when it is unavailable, and guide first-run model selection/download. Model downloads are visible, cancellable, and separate from the desktop installer.

Provide an HLNA-managed llama.cpp runtime as a self-contained fallback for fresh installs where Ollama is not already installed. Row-Bot's implementation is a strong reference: pinned runtime/model downloads with SHA-256 verification, CUDA/Vulkan/CPU builds, hardware-aware model fitting, one model at a time, authenticated loopback-only offline serving, owned process-tree cleanup, and idle shutdown that releases VRAM. Do not run Ollama and llama.cpp simultaneously unless the user explicitly needs separate models.

Expose practical model metadata: context window, quantization/size where known, supported capabilities, and approximate resource requirements. Do not silently download large models.

### Small-model execution

- Start from the previously tested Qwen3.5 2B Q4 / 16K context baseline; do not assume a larger model is required for every feature.
- Keep one model loaded and one inference request active in Low Power. Chat, tool decisions and learning reflection share the same queue.
- Use model/context-aware memory estimates including weights, KV cache, compute buffers and a GPU safety margin. A model must not consume all VRAM needed by the desktop.
- Use progressive tool discovery: expose only the relevant few tool schemas for the current request, not the entire capability catalog.
- Use deterministic code for routing, permission decisions, retries, known workflows and memory filtering. The model interprets intent and fills structured arguments; it does not set security policy.
- Optional cloud fallback is off by default and requires user consent before private context leaves the device.

## 5. Linux support (future target; hands-on validation deferred)

First target: CachyOS KDE. Then validate common Linux desktop environments and packaging formats.

Explicitly distinguish:
- Native Wayland.
- XWayland.
- X11.

Tauri shell compatibility does not imply that screen capture, global hotkeys, window enumeration, or computer control will work identically. Each capability must be validated independently.

Investigate:
- AppImage and native package options.
- Required system libraries and WebKitGTK/runtime dependencies.
- Desktop portals and permission prompts.
- GPU/hybrid graphics behavior.
- Process supervision and clean shutdown.
- Startup integration only with user consent.
- Upgrade, uninstall, and data-retention behavior.

Never make users install development tools just to run the released app.

## 6. Windows support (current development and validation platform)

Provide a standalone installer that bundles or provisions required runtimes. Validate:
- Clean install on a fresh supported Windows system.
- Model-provider discovery and connection.
- Process lifecycle and update behavior.
- File/workspace permissions.
- Browser and computer-control capabilities.
- Uninstall and user-data retention.

Do not assume Linux sandboxing or permission mechanisms map directly to Windows.

## 7. Optional voice

Evaluate sherpa-onnx for offline speech recognition, TTS, and VAD. Start with push-to-talk. Keep microphone state visible, with a reliable mute/disable control. Wake-word support is optional and must pass idle resource and false-activation evaluation.

Check the license of each downloaded voice model and language asset, not only the engine library.

## 8. Optional screen awareness

Screen awareness is not a core dependency and must be off by default. Any implementation must provide:
- Explicit opt-in.
- Visible active/paused state.
- Global pause and disable.
- App/window/region scope where practical.
- Local retention and deletion settings.
- No hidden recording.
- Resource budgets and pause behavior.
- Clear explanation of unsupported Wayland environments.

Screenpipe's current licensing and resource implications must be audited at the exact revision before redistribution. Do not rely on an older MIT release's license to justify use of a newer differently licensed version.

## 9. Installer requirements

The installer should:
- Work on a fresh supported OS without developer prerequisites.
- Bundle/provision required application runtimes.
- Offer model setup separately.
- Clearly explain optional permissions.
- Preserve user data during upgrades.
- Explain what uninstall removes and what user data remains.
- Avoid telemetry, silent background services, and unwanted startup entries.
- Provide a repair/log collection path that redacts secrets.
- Be signed where practical and include provenance/checksums.

## 10. Performance acceptance

Measure at minimum:
- Idle CPU and RAM after startup.
- Idle VRAM if applicable.
- Memory during a normal local conversation.
- Peak resource use during a tool task.
- Behavior with optional voice/screen disabled and enabled.
- Resource release after task completion.
- Responsiveness while a foreground task is active.

Set numeric budgets only after measuring the selected foundation on representative hardware. Do not invent performance claims in advance.
