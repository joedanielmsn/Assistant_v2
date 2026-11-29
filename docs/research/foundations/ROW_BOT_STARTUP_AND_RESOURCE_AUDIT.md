# Row-Bot v5.4.0 Startup and Runtime Resource Audit

**Review date:** 30 November 2026  
**Source:** `siddsachar/row-bot`, tag `v5.4.0`, commit `29f38e47f76e41ba86e866b5d91454f4fd4899c1`  
**Status:** Static source audit completed for the main application startup path. No runtime measurements have been performed.  
**Active platform:** Windows only until the user has Linux access again.

## 1. Summary

Row-Bot is feature-rich, but its startup sequence is not yet aligned with HLNA's desired Low Power default. The app starts or schedules several subsystems before the UI is marked ready. Some are conditional or mostly idle; others start a daemon, runner, scheduler, or supervisor even when the user may not need the capability during that session.

This is not proof that Row-Bot is slow or consumes excessive resources. It is a source-level map that tells us where to measure and where to add a capability lifecycle. The goal is to preserve every feature while ensuring unused capabilities do not remain active.

## 2. What the pinned startup path currently does

Main source: `src/row_bot/app.py`.

| Subsystem | Current startup behaviour | HLNA direction |
|---|---|---|
| Performance monitor and lifecycle | Starts during app startup; lifecycle manager recovers/starts owned runtime state | Keep essential process/lifecycle supervision; make optional monitoring adaptive and low overhead |
| Data cleanup and recovery | Sweeps orphan records, temp files, interrupted recordings/video edits, sandbox jobs, deliveries and background processes | Keep one-shot recovery; do not defer cleanup that protects data integrity |
| Shared imports | Warms knowledge graph, MCP runtime and tool registry before dependent workers | Keep only if required for first-use reliability; measure import time and memory, then split lightweight registry from heavy feature imports |
| Model catalog | Loads cached catalog and schedules refresh only when a cloud provider is connected | Keep cache local; perform network refresh only on user request or explicit schedule |
| Memory extraction | Starts periodic and idle extraction schedules | Low Power: no automatic model-backed extraction; manual/on-demand first |
| Document ingestion | Ensures a document supervisor exists during startup | Keep recovery, but start ingestion workers only when a document job exists |
| Dream Cycle | Starts a daemon thread unconditionally; it periodically checks whether dream conditions are met. Its configuration default currently has `enabled: true` | Low Power: disabled by default; manual run remains available; scheduled work only in user-selected quiet hours |
| Adaptive Learning | If Learning is enabled (upstream comment says it is on by default), ensures its store, resumes past-chat import and starts its quiet-hours runner; blob sweep also starts | Preserve cheap correction capture; defer imports, reflection, evaluations and training until user-configured idle/quiet hours; stop promptly on activity |
| Updater | Starts update scheduler | Low Power: no frequent background download; user-triggered check or low-frequency metadata-only check with no usage data |
| Install stats | Starts install-count sender | Remove completely from HLNA; see source audit |
| Workflows/tasks | Ensures task schema, seeds defaults and starts scheduler | Keep the scheduler only when there are active schedules; otherwise remain dormant |
| Apps/Skills catalogs | Starts local catalog service; remote refresh is separately user-configured | Keep local index; refresh only on explicit user action or selected schedule |
| Agent-run recovery | Recovers stale runs | Keep one-shot recovery |
| Plugins | Refreshes plugin runtime at startup | Do not start arbitrary plugin processes at startup; load metadata only, execute on explicit use |
| MCP | Discovers enabled servers | Discover configured servers lazily; start each server only when a tool is invoked or a user explicitly connects it |
| Channels | Imports channel modules so they self-register; only channels with `auto_start` enabled are subsequently started | Avoid importing every adapter on Low Power startup; load only configured/enabled channel adapters |
| Tunnels | Cleans up owned agents; restarts the main-app tunnel if previously enabled | Off by default; visible explicit opt-in; no auto-restart without a clear setting and status |
| OAuth/account checks | Checks immediately and schedules six-hour checks when connection checks are enabled | Off by default in Low Power; run on demand or when a user opens the relevant integration |
| Housekeeping scheduler | Checkpoint cleanup every six hours, pruning hourly, browser idle eviction every five minutes, health checks, channel state checks | Consolidate into one shared scheduler; event-driven cleanup where possible; lengthen intervals in Low Power |
| Waits and proactive engine | Registers scheduled waits and proactive jobs | Register only when the user has created a wait/rule; otherwise no periodic worker |
| Claude Code updater | Schedules daily update check | Only if the integration is installed and enabled |
| Agent/embedding prewarm | Schedules agent graph and local embedding prewarm after UI readiness | No prewarm in Low Power; warm only the component needed by the active task |

The launcher also owns a separate desktop process for the tray/window and starts the app server as a subprocess. The process model must be measured as a whole, not just the Python server.

## 3. Proposed HLNA capability lifecycle

Use a central lifecycle supervisor with explicit states:

- **Dormant:** capability code is not imported or no worker is running.
- **Starting:** user or a real queued job requested the capability; dependencies are checked.
- **Active:** the capability owns a bounded process/task set.
- **Idle:** no current work; resources are released or reduced.
- **Paused:** user selected Pause, Gaming/Focus mode, or system resource pressure requires suspension.
- **Stopping:** jobs are cancelled and child processes are reaped.
- **Unavailable:** dependencies or OS permissions are missing; do not fall back to an unsafe path.

The supervisor must own every child process and background task, expose why it is active, and stop it on demand. No model decides whether a service starts or whether a permission is granted.

## 4. Low Power default (first target)

Low Power must preserve the same available features, but keep their expensive execution dormant:

1. One foreground assistant process and one shared scheduler only when scheduled jobs actually exist.
2. No model prewarm. Load one local model only when the user starts a chat/task; one active inference queue.
3. No background Dream Cycle by default. Manual run and opt-in quiet-hours schedule remain available.
4. Keep cheap correction capture if it is demonstrably low overhead; defer LLM-based reflection, skill proposals, evaluation and past-chat import until user asks or configures quiet hours.
5. No automatic document ingestion worker without a queued job.
6. No embedding prewarm or background vector indexing. Use SQLite/FTS first; load CPU embedding model only for a user-requested semantic search.
7. No channel adapters, MCP servers, plugins, browser or voice runtime loaded until configured and needed.
8. No screen awareness or computer control in the background. Both remain off by default and user-started.
9. No OAuth health polling, remote tunnel, cloud catalog polling or proactive scans by default.
10. Keep required local data recovery and integrity checks; they are one-shot and must not be removed for performance.
11. Pause optional jobs on foreground user activity, Gaming/Focus mode, battery saver, or memory pressure. Resume only when the pause condition clears and the user policy permits it.
12. No telemetry or crash-report uploads.

## 5. Balanced and Full profiles

- **Balanced:** preserve the same capabilities, allow selected quiet-hours reflection and refresh tasks, and use modest prewarm only when the system has headroom.
- **Full:** user may enable more proactive services and longer warm windows, but security, consent, sandboxing and no-telemetry rules never change.

The profile system must not silently change model choice, share data externally, or grant tools extra permissions.

## 6. Measurements required on Windows

Do not infer performance from architecture or installer size. Use a repeatable Windows baseline with the same model and data:

- Cold launch to UI ready.
- Warm launch to UI ready.
- Idle CPU, private working set, commit, thread count and child-process count at 1, 5 and 15 minutes.
- Startup disk reads and app data growth.
- First chat latency and sustained tokens/sec with Ollama.
- Idle behaviour after the model unloads.
- Voice/browser/document/MCP capabilities measured only when individually activated.
- Gaming/Focus mode: confirm optional background jobs stop and do not restart.
- Cancel and shutdown: all owned child processes exit; no orphan model, browser, Node or helper processes remain.

Use Windows Performance Monitor/Task Manager or built-in PowerShell process counters. Record results as measurements with OS, CPU, RAM, GPU, model, context and power mode; do not compare unlike machines.

## 7. Next implementation sequence

1. Complete source/licence and payload audit.
2. Vendor the pinned upstream snapshot into Assistant_v2 (the submodule is audit-only).
3. Establish the untouched upstream Windows baseline first.
4. Add a single HLNA lifecycle supervisor and feature activation registry.
5. Make expensive startup tasks conditional behind the supervisor; preserve one-shot recovery.
6. Remove install-count telemetry and replace CUA with the HLNA Windows adapter.
7. Add Low Power defaults and pause-on-activity/Gaming mode.
8. Measure again on Windows before adjusting defaults further.
9. Port the same lifecycle contract to Linux later, then validate on CachyOS/KDE Wayland when available.

**No performance claim is made yet.** This audit identifies specific startup work to control and a measurement plan; it does not claim Row-Bot has passed resource testing.
