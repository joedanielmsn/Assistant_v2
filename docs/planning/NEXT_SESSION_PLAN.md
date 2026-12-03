# HLNA — next engineering batch

**Repository:** joedanielmsn/Assistant_v2  
**Branches:** main and integration/row-bot-v5.4.0 must remain synchronized.  
**Latest verified CI before this planning update:** Python 3.13 unit suite 72/72 and Rust process bridge integration suite 8/8 passed on Windows and Linux (GitHub Actions run 47047786616).

## Completed foundation work

- Default-deny capability broker and append-only audit sink.
- Loopback-only Ollama adapter, SQLite persistence and chat orchestration.
- Bounded background chat, cooperative cancellation and safe deferred shutdown.
- Persistent non-secret host settings with schema migration and atomic writes.
- Strict versioned IPC command router and bounded stream registry.
- Provisional Tauri v2 + React/TypeScript + bundled Python sidecar process-boundary decision.
- Python sidecar entry point with readiness handshake, bounded JSONL framing, malformed-input recovery and EOF-driven host cleanup.
- Tauri-independent Rust process bridge with fixed-argument child launch, bounded stdout reader, handshake/request-ID validation, timeout fail-closed behavior, graceful/forced shutdown and process-level integration fixture.
- Windows and Linux GitHub Actions validation for the Python and Rust suites as recorded above.

## Product/UI direction now recorded

HLNA has two separate desktop surfaces sharing one backend:

1. **HLNA Desktop** — full chat/workspace application.
2. **Helena Overlay** — a compact, movable, resizable, always-on-top companion with independent visibility and lifecycle.

Both surfaces share one HLNA Core: model/provider sessions, conversations, memory, tools, settings, permissions and the same Rust-owned Python sidecar. Closing either surface must not implicitly close the other. A deliberate app-wide exit shuts down both and the core.

The approved visual direction is a semi-transparent liquid-glass desktop UI with a dark cosmic background and ARK-inspired metallic neon accents. The overlay uses Helena's intended “The One Who Waits” holographic appearance, compact by default, with natural idle and speech-synchronised animations. Include position persistence, adjustable size/intensity, hide/pause, click-through and explicit microphone/listening indicators. Listening and screen awareness remain off by default; reduced-motion and high-contrast/low-transparency fallbacks are required.

Detailed requirements: `docs/architecture/DUAL_SURFACE_DESKTOP_AND_HELENA_OVERLAY.md`. Tauri lifecycle, tray, per-window capability and shared-host implementation details: `docs/architecture/TAURI_DUAL_WINDOW_HOST_DESIGN.md`.

## Next proof milestone — dual-surface Tauri host shell

Build a small vertical proof, not the full polished UI:

1. Add a Tauri v2 host shell with two separately identified windows: `main` (HLNA Desktop) and `helena-overlay` (Helena Overlay).
2. Give each window its own visibility, focus, size/position and close behavior. Intercept close as hide, keep the other surface and shared core alive, and add a native tray menu to reopen either window or explicitly quit HLNA.
3. Keep one Rust-owned sidecar/backend instance and prove both windows can read/write the same conversation/model state without spawning duplicate runtimes.
4. Define a narrow typed command/event allowlist. Validate caller window identity and arguments in Rust; grant the overlay only the capabilities it needs. Do not expose shell/process execution to either WebView.
5. Resolve the packaged Python sidecar through fixed Tauri resource paths; do not depend on PATH or a system Python installation.
6. Add lifecycle tests for close-to-hide, tray reopen, both windows hidden, explicit app-wide shutdown, sidecar crash and cleanup. Add a shared-state integration check.
7. Freeze the existing Python sidecar with PyInstaller and compare one-folder vs one-file startup, size, reliability and licence obligations. Do not select a packaging mode without measurements.
8. Only after the dual-window/backend boundary passes review, implement the first usable chat surface and compact overlay interaction shell. Defer high-fidelity avatar animation until lifecycle, accessibility and resource impact are measured.

## Validation and delivery rules

- Run the smallest complete set of relevant automated checks for this milestone, plus CI on Windows/Linux where supported.
- Do not claim local Windows validation until the user supplies actual output or a real Windows execution environment was used. Label GitHub Actions as CI.
- Review window lifecycle, IPC permissions, shared state, failure recovery, accessibility, privacy and resource behavior before committing.
- Commit a cohesive milestone, then synchronize `main` and `integration/row-bot-v5.4.0` with fast-forward-only updates and verify both SHAs.
- At milestone end, give the user one grouped PowerShell validation command rather than repeated small commands.

## Current limitations

No Tauri host shell, two-window UI, frozen Python sidecar, installer, live Ollama end-to-end test or resource benchmark has been completed yet. Linux/CachyOS remains a future target; Windows is the active development platform.

## Active implementation milestone — Tauri dual-surface host

Initial host implementation is now in `desktop/app` with a static Vite frontend in `desktop/ui`:

- Two separately configured Tauri windows: `main` and `helena-overlay`.
- Helena starts hidden, compact, transparent and always-on-top; both windows have independent close-to-hide behavior.
- Native tray actions reopen either surface or explicitly quit HLNA.
- One Rust-managed `SidecarClient` is created from a fixed resource path when the packaged sidecar is present. No frontend-supplied executable path or shell API exists.
- Tauri commands derive caller identity from the injected `WebviewWindow`; the overlay has a narrower command allowlist.
- The Rust pipe request is dispatched on Tauri's blocking pool; a broken bridge is dropped and its shared offline status updated.
- Minimal desktop and overlay frontends exercise status and shared conversation-list calls when the sidecar is packaged.
- CI workflow added for Windows and Ubuntu to build the frontend, test host policy and check the Tauri crate.

**Known incomplete gate:** the frozen Python sidecar is not yet bundled. Until that packaging/licensing gate is completed, the app deliberately reports backend-offline instead of silently falling back to system Python. This implementation has not yet passed CI or a local Windows build.
