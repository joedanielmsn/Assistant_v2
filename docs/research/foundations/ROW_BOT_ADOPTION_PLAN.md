# Row-Bot Adoption Plan and Proof-of-Fit Gates

**Status:** User approved proceeding with Row-Bot v5.4.0 as the foundation direction on 30 November 2026. The user currently has a new Windows-only environment and cannot access the former CachyOS setup. All immediate development and proof-of-fit work must run on Windows. Adoption remains conditional on exact-source/licence verification and focused proof-of-fit. LaRuche v1.7.0 is the fallback. The upstream source remains an audit-only submodule at `upstream/row-bot`; before product implementation it will be converted into a traceable Git subtree inside Assistant_v2 so the complete source lives in the one HLNA repository.

## Why Row-Bot leads the current shortlist

- Apache-2.0 and actively maintained; latest inspected release 5.4.0 (29 November 2026).
- Broadest feature coverage in the current shortlist: local/cloud models, memory, adaptive learning, skills, workflows, MCP, browser automation, computer use, voice, channels, scheduling and subagents.
- More developed learning lifecycle than a basic memory summarizer: deterministic correction capture, held-out examples, nightly diagnosis, tested skill proposals and user approval.
- Strong application-level security architecture: authenticated localhost API, device-bound sessions, policy-bound native grants, exact tool approvals, unknown MCP effects locked, and unattended Ask actions refused when nobody can approve.
- Managed llama.cpp runtime with pinned/checksummed downloads, hardware-aware fitting, one model at a time, loopback-only offline inference, process-tree ownership and idle GPU release.
- Self-contained Windows installer with embedded Python and prebuilt UI assets; Node is build-time only. Portable Node/uv runtimes can be installed privately for MCP servers.
- Existing Ollama support means the user's current model can remain the preferred provider.

## Reuse if selected

Keep the mature upstream application rather than rebuilding its whole UI and agent runtime:

- Desktop UI and local application server.
- Agent loop, tool catalog, progressive tool discovery and context compaction.
- Model/provider abstraction, Ollama connector and managed llama.cpp runtime.
- Memory store, learning capture, held-out evaluation, skill proposals and release/rollback lifecycle.
- MCP client, managed Node/uv runtimes, server catalog and per-tool approval UI.
- Browser automation, voice pipeline, channels, scheduling and specialist agents as optional capabilities.
- Session/authentication layer, permission center and approval activity history.

## Required HLNA changes

### Resource and model profile

- Keep Ollama as preferred provider; managed llama.cpp is the fresh-install fallback.
- One loaded model, one inference request and one active agent in Low Power.
- Use the known Qwen3.5 2B Q4 model as the first local baseline. Row-Bot's separate readiness gate requires 32K for Agent Mode and 16K for Chat Only; the compact prompt profile activates at 32K and below, but does not change that gate. Qwen3.5-2B officially supports 262K native context and non-thinking by default, but test a fixed 32K setting rather than Auto 65K.
- A source-level acceptance test keeps the prepared 32K system prompt plus schemas below 36% of the window and fits a synthetic 6K web result. This is a prompt-fit test, not proof that a 2B model performs well on multi-step tasks.
- Published third-party Q4_K_M 32K memory estimates vary roughly from 2.4 to 3.2 GB depending on runtime assumptions. On a 4 GB GPU this is potentially tight, especially during gaming. Treat 32K Agent Mode as a measured gate, not a guaranteed hardware fit; check actual Ollama allocation and VRAM under normal desktop use.
- Use the small-context profile: core tools/bridges only, tool_search/tool_invoke for the rest, concise schemas and a few relevant memories.
- Keep Qwen3.5 in non-thinking/provider-default mode.
- Use FTS-first memory; smaller embeddings only when needed, CPU-only and auto-unloaded.
- Preserve adaptive learning without keeping a second agent active: leave cheap per-turn capture and deterministic correction detection enabled (the writer is asynchronous and exits when idle); defer diagnosis, proposal drafting and held-out evaluation to user-configured quiet hours, cap them to a small number of low-effort calls, and stop when the user returns. Keep experimental learning-method comparisons and personal-model fine-tuning off by default.
- Configure conversation-to-memory extraction and Dream Cycle separately from learning capture. Both are optional scheduled LLM workloads; default them off in Low Power and never make them prerequisites for learning from corrections.
- Personal-model fine-tuning off. The smallest current Row-Bot local training tier requires 16 GB VRAM; the known 4 GB GPU should use lessons and skills, not weight training.
- Stop the managed model after a configurable idle period (shorter than upstream's 30 minutes in Low Power). Preserve a visible option to keep it warm.

### Capability profiles: same features, different activity budgets

Profiles must not hide or permanently remove features. They control which services stay resident, how many jobs may run, and when expensive work is allowed.

| Capability | Low Power (default on modest hardware) | Balanced | Full |
| --- | --- | --- | --- |
| Chat/model | One loaded model, one inference queue, one active agent; unload after short idle | One model; slightly longer warm period; bounded task queue | User may keep model warm and allow more parallel work if hardware has headroom |
| Tool discovery | Core schemas only; discover other tools on demand | Same progressive discovery | Same; never inject the full catalogue by default |
| Memory | SQLite/FTS first; retrieve only a few relevant records | FTS plus on-demand CPU embeddings | Optional scheduled indexing/refinement |
| Adaptive learning | Cheap capture and correction detection always available; reflection only when manually requested | Small quiet-hours diagnosis/evaluation budget | Larger user-configured quiet-hours budget; still never changes permissions |
| Dream Cycle / extraction | Off unless manually run | Optional scheduled, only when idle | User-configured schedule with strict stop-on-activity |
| Browser / MCP / plugins | Start only for the active task; sandbox each process | Same | Same; isolation is never relaxed |
| Voice | Push-to-talk; load STT/TTS only during session | Optional short warm window | Optional wake-word/continuous mode only with explicit consent |
| Screen/computer use | Off by default; user-started, visible, immediate stop | Same | Same; no hidden capture |
| Channels / automations | Only explicitly configured integrations; no empty polling schedulers | Configured channels and scheduled jobs | More schedules allowed, with resource caps and approval rules unchanged |

The profile selector may recommend Low Power based on measured RAM/VRAM and model fit, but the user can override it. If the device is under pressure, HLNA should defer or pause optional jobs rather than degrade foreground interaction. Security, consent and sandbox guarantees remain identical in every profile.

### Compare the local tool-use model candidates

Do not assume the general Qwen3.5-2B model is the only viable local agent model. The focused comparison now includes:
- Qwen3.5-2B Q4 as the general-purpose control.
- Toolcall-2B Q4 as a same-size Qwen3.5 tool-use fine-tune. It reports improved function-calling scores but weaker refusal/irrelevance behavior, so the broker must remain default-deny.
- BotPsy-0.8B Q4/Q8 as a smaller specialist. It is not suitable for personal/sensitive data and should only be evaluated on generic synthetic low-risk tasks.

All are model-only alternatives, not foundations. Keep one model loaded at a time and compare on the same actual laptop, context size, inference engine and representative tasks. See [LOCAL_AGENT_MODEL_COMPARISON.md](LOCAL_AGENT_MODEL_COMPARISON.md).

### Optional specialist model: BotPsy-0.8B

BotPsy is an evaluation candidate, not the default assistant model:

- Its Q4_K_M GGUF is about 0.53 GB and Q8_0 about 0.81 GB. The publisher reports strong tool-use results for a 0.8B model; Q4 loses about 1.5 points on average across its published ten-benchmark comparison.
- It was trained and evaluated in thinking mode. Use a local llama.cpp endpoint with thinking explicitly enabled; do not assume Qwen3.5-2B's non-thinking default applies.
- Row-Bot can connect to a local OpenAI-compatible llama.cpp endpoint and probe structured tool calls plus a tool-result round trip. Require that probe and real task tests to pass.
- Test Q8_0 first if memory allows; Q4_K_M is the low-memory option. The publisher's GGUF tests ran on H100 hardware, so no laptop speed or quality assumption is valid.
- Restrict evaluation to synthetic or generic non-sensitive tasks. The model card explicitly excludes personal information, money, health and other sensitive applications. Do not give it access to HLNA private memory, personal files, email, messages, calendar data or credentials.
- Its strongest role may be generic low-risk function routing, not general reasoning or deep research. The main assistant remains Qwen3.5-2B or another validated general model. Keep one model resident at a time and measure swap latency before considering both.
- Never let BotPsy or any other model decide permissions, approvals, identity, or whether an action is safe.

See [BOTPSY_SMALL_AGENT_MODEL_AUDIT.md](BOTPSY_SMALL_AGENT_MODEL_AUDIT.md) for benchmarks, license, limitations and the focused evaluation plan.

### Security and privacy

- Set every new conversation to Ask, not upstream Auto. Hands-off remains unavailable until the user explicitly enables a narrowly scoped mode.
- Disable ordinary host shell execution by default. Model-generated code must use a fail-closed OS sandbox; no silent host fallback.
- Replace Docker-only Developer isolation with Windows AppContainer/Job Object and Linux Landlock/seccomp/cgroup or another verified backend. Add explicit CPU/RAM/PID caps.
- Run all stdio MCP and plugin processes in the same OS sandbox. Keep Row-Bot's private runtime, hash-pinned dependencies, minimal environment, source revision and process-tree ownership protections.
- Disable install-count telemetry by default and remove the CUA Driver integration. Replace computer use with Windows UI Automation + Windows.Graphics.Capture and Linux XDG Desktop Portal/PipeWire/EIS.
- Keep API access localhost-only; remote access stays off unless explicitly configured.
- Preserve per-tool approval and policy revision binding. Do not let learning, plugins or the model change permissions.

### Platform and packaging

- Windows first: reuse the self-contained Inno Setup package, verify WebView2 on a clean Windows 10/11 image, retain no-admin per-user installation, and expose local model downloads as explicit user actions.
- CachyOS later: the upstream Linux tarball is self-contained but defaults to browser/no-tray mode and has a command-line bootstrapper. Build a polished native desktop package and portal-based screen/computer adapters; validate KDE Plasma Wayland.
- Keep all source, patches, build scripts, installers, tests and releases in Assistant_v2.

## Proof-of-fit gates for staged adoption

The goal is one focused validation pass, not a long custom test cycle.

1. **Local model:** Connect the existing Ollama Qwen3.5 2B Q4 model at fixed 32K. Confirm the runtime readiness probe, Agent Mode, tool discovery, one simple file action, one browser action and correct approval prompts. Run a short multi-step sequence and record prompt token use, first-token latency, tokens/sec, tool-call errors and response quality. A successful probe alone is not sufficient.
2. **Resource profile:** Measure idle app RSS/CPU with no model loaded; then measure one chat, one browser task and one learning reflection separately. Record model VRAM/RAM at 16K and 32K, confirm unload releases VRAM, and repeat while a game is running only if the user wants to test that workload. Do not infer runtime cost from installer size.
3. **Fresh Windows install:** Install on a clean Windows 10/11 image without Python, Node, Git, Docker or Ollama. Confirm the app opens, local runtime setup is guided, and no install-time network access is required.
4. **Security changes:** Verify host shell is unavailable by default, unknown MCP effects require approval, no-approver actions refuse, MCP/plugin processes fail closed without sandbox, and all telemetry is off.
5. **Platform path (deferred):** Keep the Linux packaging design documented, but do not block Windows proof-of-fit on inaccessible CachyOS hardware. Validate native KDE Wayland packaging when a Linux environment becomes available.

No numeric RAM ceiling is fixed yet because the application baseline has not been measured. The pass/fail review should focus on: near-zero idle CPU, no automatic model calls in Low Power, no resident model after idle shutdown, acceptable 2B tool performance, and no loss of access to optional capabilities.

## Fallback if Row-Bot fails

- **LaRuche:** second whole-app option if a Rust/Tauri foundation proves materially lighter. It needs a new approval broker because MCP/CLI/background routes bypass or weaken the chat approval path.
- **PicoClaw:** possible lightweight Go agent backend if the user later accepts a custom desktop shell and a larger integration effort. Its ToolApprover hook is promising, but the hook must be mandatory and the project is less active.
- **Athen:** keep as a native-shell reference, not a current foundation recommendation; its release activity is stale and its MCP/shell security paths need work.
- **Sentient:** approval/provenance reference only until the user explicitly chooses whether AGPL-3.0-only is acceptable.

## Decision

Row-Bot is the leading candidate to validate, not yet the selected foundation. If it passes the focused resource and security gates, it offers the shortest reuse-first path to the full HLNA feature vision. If it fails, use the evidence above to choose LaRuche or a lightweight Go/Rust composition rather than forcing Row-Bot to fit.


## Final source and packaging correction — 30 November 2026

The exact v5.4.0 release is pinned to commit 29f38e47f76e41ba86e866b5d91454f4fd4899c1 (Apache-2.0). The release tag object is unsigned, but the target commit is GitHub-verified as signed. The published Windows installer is 433,819,528 bytes and the Linux x86_64 tarball is 819,087,223 bytes. The Windows Inno Setup package bundles embedded Python and runtime dependencies; Node is required only when building the client/package. The package does not download Python packages during installation.

The Windows launcher uses pywebview. Its Chromium renderer depends on WebView2 Runtime, which is included with Windows 11 and most Windows 10 installations but is not guaranteed on every Windows 10 device. HLNA's installer must detect and provision WebView2 or provide a verified fallback. For developers building the installer from source, the upstream PowerShell builder additionally requires Node v24.15.0 exactly, Python 3.13.2 by default, Visual Studio Build Tools with the C++ x64 workload, and Inno Setup; these are build-machine requirements, not end-user requirements. The current upstream installer script does not itself make that dependency a documented guaranteed component.

Row-Bot 5.4.0 Learning is enabled by default. It captures the user's corrections, stopped replies, retries, declined actions and failures; it excludes other people's chats, incognito chats, autonomous work and secrets. Quiet-hours analysis has a default monthly model-call budget of 2M tokens, with Ask First for applying changes. Experimental learning and personal-model training are separate opt-ins. HLNA Low Power should preserve cheap capture but set the Learning model-call budget to zero by default; Balanced and Full can expose user-configurable quiet-hours budgets. This keeps adaptive learning available without scheduling inference on the reference 4 GB GPU by default.

The no-telemetry requirement is stricter than upstream:
- Row-Bot install statistics send a daily random identifier, version and system by default. Set ROW_BOT_INSTALL_COUNT=0 and remove the feature from the HLNA build.
- The upstream CUA Driver sends product events to PostHog and cannot be disabled/rebranded by Row-Bot. Do not ship it; replace it with the native Windows and KDE Wayland adapters in the blueprint.
- Update checks and explicitly enabled model/app catalogs are service contacts rather than install telemetry; document them and make optional connections visible.

The exact final reuse boundary, security policy, resource profile and implementation sequence are in [FINAL_FOUNDATION_AND_IMPLEMENTATION_BLUEPRINT.md](FINAL_FOUNDATION_AND_IMPLEMENTATION_BLUEPRINT.md).


## Current Windows-only development environment

The user's current machine is a fresh Windows environment. Treat Windows as the only available build/test platform until told otherwise. The immediate plan is to clone/init the pinned submodule on Windows, install the exact build-time toolchain in an isolated and reproducible way, run the smallest supported frontend/backend build, and then perform the focused proof-of-fit. Do not require Node 26/npm 12 from the prior machine: the pinned frontend explicitly declares Node >=24.15.0 <25 and npm >=11 <12, and the installer script checks for Node v24.15.0 exactly. Linux/CachyOS packaging and validation are deferred, not dropped.


## Current Windows work artifacts

- [Windows development guide](WINDOWS_DEVELOPMENT_SETUP.md)
- [Windows preflight script](scripts/windows-preflight.ps1)
- [Dependency licence inventory tool](scripts/audit_dependency_licenses.py)
- [Pinned source/licence audit](ROW_BOT_V5_4_0_SOURCE_AUDIT.md)
- [Startup and resource audit](ROW_BOT_STARTUP_AND_RESOURCE_AUDIT.md)

The user currently has access only to Windows. Stage 2 therefore proceeds on Windows; Linux validation is deferred until Linux access returns.
