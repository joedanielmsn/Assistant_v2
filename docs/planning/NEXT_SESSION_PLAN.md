# HLNA — next engineering batch

**Repository:** `joedanielmsn/Assistant_v2`  
**Branches:** `main` and `integration/row-bot-v5.4.0` remain synchronized.  
**Latest verified CI:** 68/68 tests passed on Windows and Linux (Python 3.13).

## Completed

- Default-deny capability broker and append-only audit sink.
- Loopback-only Ollama adapter, SQLite persistence and chat orchestration.
- Bounded background chat, cooperative cancellation and safe deferred shutdown.
- Persistent non-secret host settings with schema migration and atomic writes.
- Strict versioned IPC command router and bounded stream registry.
- Provisional desktop process-boundary ADR: Tauri v2 + React/TypeScript + bundled Python sidecar, private stdio.

## Implemented; awaiting CI

- Python sidecar entry point with readiness handshake.
- Newline-delimited request/response framing, 1 MiB request and response caps.
- Oversized-frame draining, malformed-input recovery and EOF-driven host cleanup.
- Tests for handshake, request/response, malformed and oversized frames, response limits and shutdown.

## Next proof milestone

1. Add a Rust/Tauri host spike that starts the packaged sidecar, buffers stdout lines, writes requests, validates the handshake and maps events to the UI.
2. Verify Rust/Cargo and the Windows native build toolchain on the user's machine before the first local Tauri build.
3. Package the Python sidecar with PyInstaller and compare one-folder vs one-file startup, size, reliability and licence obligations.
4. Test child crash, pending-call failure, graceful shutdown and forced cleanup.
5. Build only the first chat/conversation desktop slice after the transport and capability boundaries pass review.

No Tauri UI, Rust host, frozen sidecar, installer, live Ollama test or resource benchmark is claimed yet. Linux/CachyOS remains a future target.
