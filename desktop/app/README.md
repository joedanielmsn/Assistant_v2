# HLNA Tauri desktop host proof

This crate is the first Tauri v2 host shell for two independently managed surfaces:

- `main`: full HLNA Desktop.
- `helena-overlay`: compact, initially hidden, always-on-top Helena surface.

Both windows use one Rust-owned `SidecarClient`. The host resolves a fixed packaged sidecar path under the Tauri resource directory and starts at most one child process. It does not accept executable paths or process arguments from WebView content.

## Lifecycle

- Window close is intercepted and converted to hide.
- The native tray menu can reopen either surface.
- Only the explicit Quit HLNA tray action initiates app-wide shutdown.
- Shutdown closes sidecar stdin, waits up to two seconds, then uses bounded force/reap behavior.
- Closing either window does not terminate the shared host.

## Command boundary

The invoking `WebviewWindow` is injected by Tauri. Rust derives surface identity from that trusted context; it does not trust a caller-supplied window label. `host_request` accepts only the Python router's known command set, with a narrower allowlist for Helena Overlay. Neither window receives a shell/process execution API.

## Current proof limitations

The Python sidecar is not yet frozen or bundled. Until the expected resource binary exists, the UI reports the backend as offline while the Tauri windows and tray lifecycle remain available. The next packaging step must freeze the current Python sidecar, reconcile its dependency licences and bundle it at the fixed resource path before live backend commands can pass.

The UI is deliberately a functional shell, not the approved final liquid-glass/avatar design. Helena's canonical visual reference, drag/resize persistence, click-through, microphone controls and speech-synchronised animation remain later UI work.

## Build

From the repository root:

```powershell
npm --prefix .\\desktop\\ui install
npm --prefix .\\desktop\\ui run build
cargo test --manifest-path .\\desktop\\app\\Cargo.toml
cargo check --manifest-path .\\desktop\\app\\Cargo.toml
```

A local Windows build has not yet been validated.
