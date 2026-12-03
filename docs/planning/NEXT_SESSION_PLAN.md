# HLNA — next engineering batch

**Repository:** `joedanielmsn/Assistant_v2`  
**Branches:** `main` and `integration/row-bot-v5.4.0` are synchronized.  
**Latest verified commit:** `549d4f7daade94d41c8cf6da97968bd934547010`

## Completed and CI-validated

- Default-deny capability broker and append-only audit sink.
- Loopback-only Ollama REST adapter, SQLite conversation persistence and chat orchestration.
- Host composition root, bounded background streaming, cooperative cancellation and safe deferred shutdown.
- Versioned request/event contracts.
- Persistent non-secret host preferences with schema versioning, migration and atomic replacement.
- Strict transport-neutral IPC command router with explicit command allowlist, payload limits, bounded stream registry and structured errors.

**Latest CI:** 68/68 unit tests passed on Windows and Linux with Python 3.13.

## Architecture decision recorded

Provisional Windows desktop direction: Tauri v2 + React/TypeScript + a bundled Python sidecar, with Rust as the trusted process and private stdio as the first local transport. This reuses the tested host without exposing an unauthenticated TCP listener or requiring system Python. It remains a proof-of-fit recommendation, not a production implementation decision.

See `docs/architecture/DESKTOP_PROCESS_BOUNDARY_AND_LOCAL_IPC_DECISION.md`.

## Next proof milestone

1. Verify Rust/Cargo, MSVC build tools and Tauri prerequisites on the Windows development host. Do not ask for this until the architecture proof is ready to run as one grouped check.
2. Build a minimal Python sidecar entry point around `HostRuntime.from_settings` and the existing JSON command router.
3. Add bounded newline framing, startup handshake, request-ID validation, stderr-only diagnostics and graceful shutdown.
4. Create a minimal Rust/Tauri host spike that launches the frozen sidecar, exchanges requests and maps chat events to the frontend.
5. Compare PyInstaller packaging modes for size, cold start, reliability and license obligations.
6. Keep the WebView limited to explicit Tauri commands/capabilities; no direct shell execution, generic filesystem or process access.
7. Continue Row-Bot adoption gates in parallel: payload hashes/provenance, dependency-license reconciliation, install telemetry removal and Windows automation replacement.

No desktop UI, authenticated local transport, frozen Python binary, installer, live Ollama test or resource benchmark is claimed yet. Linux/CachyOS remains a later target.
