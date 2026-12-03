# Tauri dual-window host lifecycle design

**Status:** Engineering design for the next proof milestone  
**Date:** 3 December 2026  
**Target:** Windows first; CachyOS/Linux compatibility remains a later validation gate.

## 1. Decision

Implement two named Tauri windows over one Rust-owned host:

- `main` — HLNA Desktop.
- `helena-overlay` — compact Helena companion.

They are separate windows with separate presentation state, not one window with a docked panel. Both call the same narrowly scoped Rust application state and the same Python sidecar. The sidecar and model supervisor must not be created per window.

## 2. Process and lifecycle ownership

Tauri owns the application event loop and Rust host. The Rust host owns one shared `SidecarClient` and the shared backend state.

Window close should mean **hide**, not terminate the process:
- Intercept each window's close request and prevent destruction.
- Hide only the requesting window.
- Keep the other window and shared backend running.
- Provide tray actions to show HLNA Desktop, show/hide Helena Overlay, and explicitly quit HLNA.
- Prevent an implicit application exit when all windows are hidden; only the explicit Quit action begins app-wide shutdown.
- On explicit quit, stop accepting commands, request bounded sidecar shutdown, then allow the process to exit. Preserve the bridge's kill/reap fallback.

This avoids tying the backend lifetime to the main window and makes either surface independently dismissible/reopenable. The UI must distinguish Hide from Quit so users are not surprised.

Tauri's `RunEvent::ExitRequested` exposes `prevent_exit()` for applications that need to remain alive after the last window is closed. Window close-request events can be intercepted before destruction. Use these deliberately rather than relying on default last-window behavior.

## 3. Tray behavior

Create one native tray icon with a small menu:
- Open HLNA Desktop.
- Show Helena Overlay.
- Hide Helena Overlay (or a single toggle whose label reflects current state).
- Quit HLNA.

Tray menu actions are host-owned and do not require a WebView to be alive. The explicit Quit action sets an application shutdown state and exits through one coordinated path. Do not make left-click tray behavior the only way to access the menu; Windows is the initial platform, and tray event behavior differs across desktop environments.

A system tray is an initial lifecycle affordance, not a substitute for a future first-class app menu or onboarding explanation.

## 4. Window identity and command authorization

Use exact stable labels: `main` and `helena-overlay`. Commands must derive the invoking window identity from Tauri's injected caller context, not trust a window label supplied by frontend payload.

- Define separate capabilities for each window.
- Keep the capability list explicit in `tauri.conf.json`; do not accidentally auto-include every capability file.
- Keep the overlay capability set smaller than the desktop set.
- Do not expose shell/process execution, arbitrary filesystem access, generic IPC dispatch or arbitrary command invocation to either WebView.
- Expose narrow typed commands such as read assistant status, submit chat text, poll/cancel a known conversation stream, request overlay visibility, and update permitted overlay presentation preferences.
- Route all tool execution through the existing Python command allowlist and HLNA capability broker.
- Where practical, restrict application command exposure through Tauri's app manifest as an additional layer; retain runtime capability checks as the per-window boundary.

A window label is a routing fact, not an authorization token. Rust validates both the caller identity and each operation's allowed surface.

## 5. Shared state and concurrency

Wrap the single bridge/backend owner in managed Rust state with explicit synchronization. The current bridge serializes one request at a time, so do not imply concurrent sidecar request multiplexing. Requests from both windows must pass through one queue/lock and retain request IDs and bounded timeouts.

The first proof should establish shared state with simple safe commands (health/status, list models, create/list conversation) before chat streaming. Streaming can use the current bounded poll operation; Rust forwards events only to the appropriate window(s). A sidecar crash must fail pending calls, update both surfaces to a clear offline state and avoid spawning a second process automatically until a deliberate restart policy is implemented.

## 6. Sidecar executable resolution

Keep process creation in trusted Rust code; do not grant WebViews the Tauri shell plugin's spawn/execute permission. Resolve the packaged sidecar using the fixed Tauri resource/external-binary layout selected at build time. Do not search PATH, accept an executable path from a window, or require system Python.

The existing `SidecarClient::spawn` API is the process primitive. Its executable and data directory must come from trusted host configuration and OS app-data/resource resolution, never WebView input.

Tauri's sidecar packaging documentation describes target-triple-suffixed binaries and Rust-side startup. The exact packaging mode and resource path must be verified with a built Windows app before it is treated as production-ready.

## 7. First implementation order

1. Add a minimal Tauri v2 application crate and configuration.
2. Create the two named windows with conservative defaults; overlay starts compact and can be independently shown/hidden.
3. Add separate capability files and an explicit capability allowlist.
4. Add managed shared host state with a single sidecar owner and a clean shutdown path.
5. Add tray menu and close-to-hide behavior; test both windows hidden, one visible, and explicit quit.
6. Add narrow health/model/conversation commands and prove both windows share one backend state.
7. Add the first small frontend surfaces only after lifecycle and command boundaries pass review.
8. Add PyInstaller packaging and measure one-folder vs one-file output before choosing.
9. Add automated lifecycle/shared-state tests and a Windows build smoke. Linux CI can compile/test the platform-neutral pieces; native Linux WebView dependencies and CachyOS behavior require their own validation.

## 8. Required tests

- Both windows are created with exact labels and distinct configuration.
- Closing main hides only main; overlay remains usable.
- Closing overlay hides only overlay; main remains usable.
- Both hidden does not terminate the host; tray can reopen either.
- Tray Quit triggers one coordinated shutdown.
- Exactly one sidecar instance is owned for the app instance.
- Requests from both surfaces share the same serialized bridge and state.
- Overlay cannot invoke desktop-only commands.
- Neither window can invoke generic shell/process execution.
- Sidecar crash and timeout are surfaced consistently to both windows.
- Shutdown reaps the child, including forced cleanup after the grace period.

## 9. Official Tauri references

- Capabilities and per-window scoping: https://v2.tauri.app/security/capabilities/
- Runtime authority and permission enforcement: https://v2.tauri.app/security/runtime-authority/
- Window close-request event and prevent-default behavior: https://v2.tauri.app/reference/javascript/api/namespacewindow/
- App event loop and preventing exit after all windows close: https://v2.tauri.app/develop/plugins/
- Native system tray and menu events: https://v2.tauri.app/learn/system-tray/
- Bundling sidecar binaries: https://v2.tauri.app/develop/sidecar/
- Window state persistence: https://v2.tauri.app/plugin/window-state/



## 10. Version baseline and toolchain fit

As of 3 December 2026, the official Tauri release index lists **Tauri 2.13.0**, **Tauri CLI 2.13.0** and **JavaScript API 2.13.0** (released 28 November 2026). The corresponding **tauri-build 2.8.0** release declares Rust MSRV 1.92.0. Pin these exact versions for the first proof rather than floating across minor releases; commit Cargo.lock and package-lock.json with the implementation.

The user's verified Windows toolchain is Rust/Cargo 1.100.1 with the MSVC target and Visual Studio Build Tools, so it exceeds the documented 1.92.0 MSRV. This is a compatibility observation, not a claim that the Tauri app has been built locally.

Use the Rust `std::process` bridge already in `desktop/host`. Do not add the Tauri shell plugin merely to launch the sidecar: frontend windows must not receive shell spawn/execute permissions. Keep process creation inside trusted Rust host code.

Official release references:
- Tauri ecosystem releases: https://v2.tauri.app/release/
- Tauri 2.13.0 crate release: https://docs.rs/crate/tauri/2.13.0
- tauri-build 2.8.0 and MSRV: https://beta.tauri.app/release/tauri-build/
