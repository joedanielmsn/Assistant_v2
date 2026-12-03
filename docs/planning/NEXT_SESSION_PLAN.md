# HLNA — next engineering batch

**Repository:** joedanielmsn/Assistant_v2  
**Branches:** main and integration/row-bot-v5.4.0 remain synchronized.  
**Latest verified Python CI before Rust bridge:** 72/72 tests passed on both Windows and Linux.

## Completed

- Default-deny capability broker and append-only audit sink.
- Loopback-only Ollama adapter, SQLite persistence and chat orchestration.
- Bounded background chat, cooperative cancellation and safe deferred shutdown.
- Persistent non-secret host settings with schema migration and atomic writes.
- Strict versioned IPC command router and bounded stream registry.
- Provisional desktop process-boundary ADR: Tauri v2 + React/TypeScript + bundled Python sidecar, private stdio.
- Python sidecar entry point with readiness handshake, bounded JSONL framing, malformed-input recovery and EOF-driven host cleanup.
- Tauri-independent Rust process bridge: fixed-argument child launch, bounded stdout reader, handshake and request-ID validation, timeout fail-closed behavior, graceful/forced shutdown and process-level integration fixture.

## Current validation state

- Python sidecar and IPC suite: 72/72 passed on Windows and Linux in GitHub Actions for commit 5de6b35b50a7dea10e97fce75822dfbb287c54f5.
- Rust bridge tests added to the Windows/Linux CI matrix in the current batch; results pending.
- No frozen Python sidecar, Tauri UI, installer, live Ollama test or resource benchmark is claimed yet.

## Next proof milestone

1. Confirm Rust bridge CI on Windows and Linux.
2. Add the Tauri v2 host shell with fixed sidecar resource resolution, a narrow command allowlist and main-window-only capabilities.
3. Package the Python sidecar with PyInstaller and compare one-folder vs one-file startup, size, reliability and licence obligations.
4. Test child crash, pending-call failure, graceful shutdown and forced cleanup end-to-end.
5. Build only the first chat/conversation desktop slice after the transport and capability boundaries pass review.

Linux/CachyOS remains a future target; Windows is the active development platform.
