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

The Windows packaging proof now stages CPython 3.14.10's official embeddable distribution, a deterministic archive of the first-party hlna package, a restrictive python314._pth search path and a file-hash manifest. The staging script verifies the upstream archive SHA-256 and smoke-tests the actual runtime with Python-related environment variables poisoned, PATH removed, and paths containing spaces and Unicode. This is a CI proof, not yet a user-machine installer or clean-machine C-runtime/WebView2 validation. Non-Windows packaged runtimes remain unimplemented.

The UI is deliberately a functional shell, not the approved final liquid-glass/avatar design. Helena's canonical visual reference, drag/resize persistence, click-through, microphone controls and speech-synchronised animation remain later UI work.

## Build

From the repository root:

```powershell
npm --prefix .\\desktop\\ui install
npm --prefix .\\desktop\\ui run build
cargo test --manifest-path .\\desktop\\app\\Cargo.toml
cargo check --manifest-path .\\desktop\\app\\Cargo.toml
```

The Windows installer build uses the pinned Tauri CLI 2.12.1 and enables Tauri's Visual C++ runtime bundling for NSIS/MSI. The staged CPython distribution itself contains vcruntime140.dll and vcruntime140_1.dll; the Universal CRT and clean-machine dependency closure still require validation. CI now builds both installer formats after staging the runtime. A local Windows build has not yet been validated.
