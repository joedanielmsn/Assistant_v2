# Architecture decision — Windows desktop host and local IPC

**Status:** Provisional recommendation; implementation and packaging proof required  
**Date:** 2026-12-03  
**Scope:** First Windows desktop shell and the boundary between the WebView, trusted Rust host and HLNA Python runtime.

## Context

HLNA now has a transport-neutral Python command router, versioned JSON request/response contracts, a local-first host runtime and bounded background chat workers. The desktop must preserve the user's fresh-install goal: no system Python, Node.js or developer toolchain should be required to run HLNA.

The current Python runtime is deliberately standard-library-only. Replacing it wholesale with Rust now would discard tested work and create a large migration before the first usable desktop workflow. Conversely, exposing a Python HTTP server or unauthenticated local TCP listener would create an unnecessary network-facing trust boundary.

## Recommended first desktop shape

Use **Tauri v2 + React/TypeScript + a bundled Python sidecar**, with Rust as the trusted desktop process and sole owner of the sidecar lifecycle.

```text
React / TypeScript (WebView)
          |
          | Tauri commands / events
          | restricted to the local main window
          v
Rust host (trusted process)
  - validates UI command arguments
  - owns child process and lifecycle
  - serializes requests to one sidecar channel
  - bounds frames, responses and wait times
  - maps sidecar events to UI events
          |
          | private inherited stdin/stdout pipes
          | newline-delimited JSON, one request/response
          v
Bundled HLNA Python sidecar
  - HostRuntime.from_settings(...)
  - IpcCommandRouter
  - SQLite, broker, Ollama client, chat workers
          |
          | HTTP loopback only
          v
Local Ollama service
```

The Rust host starts the packaged sidecar itself. The frontend never chooses an executable, path, command-line argument or arbitrary sidecar command. The frontend invokes only named Tauri commands; those commands call a fixed Rust bridge API.

The Python process reads one bounded JSON request per stdin line, passes it to `IpcCommandRouter.dispatch_json`, and writes exactly one compact JSON response per stdout line. Protocol output is stdout-only; diagnostic logs go to stderr. The Rust bridge must handle partial stdout chunks and line framing rather than assuming one read equals one message. It serializes request/response exchanges so concurrent UI calls cannot mismatch responses.

The current `chat.next_event` bounded poll is suitable for this first request/response bridge. Rust can map returned events to Tauri events for the UI. If polling proves inefficient, a later protocol version can add a dedicated asynchronous event channel without changing the command allowlist.

## Why this boundary

### Prefer private stdio pipes for the first single-parent/single-child design

- The sidecar is created by the trusted Rust host; there is no listening socket or discoverable service endpoint.
- The communication handles are passed to the child process rather than exposed as a named global endpoint.
- The transport is local to the parent/child lifecycle and can be closed when the desktop exits.
- The existing JSON command envelope remains reusable; only its framing adapter changes.
- The sidecar is a packaged executable, so the end user does not need a system Python installation.

This is a practical process boundary, not protection against a compromised Rust host, compromised sidecar, same-user process injection or malicious code already running with the user's account.

### Do not use an unauthenticated localhost HTTP/TCP listener

A loopback address is not caller authentication. A local listener adds port selection, origin handling, request authentication and lifecycle/port-collision concerns. No current requirement needs other local applications to connect to HLNA.

### Do not start with Windows named pipes

Named pipes are a valid future option if HLNA needs multiple independent local clients or a separately managed service. They are not the simplest first boundary. Microsoft documents that the default named-pipe security descriptor grants read access to Everyone and anonymous accounts; a local-only pipe needs an explicit restrictive DACL, and logon-SID/network protections must be considered. A named pipe therefore still needs deliberate security design and testing.

### Keep the Tauri WebView boundary narrow

- Define explicit Tauri capabilities for the main window only.
- Explicitly list enabled capabilities; do not rely on accidental auto-inclusion of every capability file.
- Restrict registered commands through the application manifest where supported.
- Do not grant the WebView direct shell-plugin spawn/execute permission.
- Do not expose generic process, filesystem, shell, plugin or arbitrary RPC commands.
- Treat every WebView-to-Rust argument as untrusted and validate it again in Rust and Python.
- Keep the Python command allowlist as a second independent boundary, not a substitute for Tauri command restrictions.

Tauri's own security documentation emphasizes that WebView-to-core messages must be strongly defined and access-controlled, and that capabilities constrain which windows/webviews may invoke commands. Capabilities do not protect against malicious Rust code or incorrect checks inside command implementations.

## Sidecar lifecycle and protocol requirements

Before UI integration, the Rust bridge must prove:

1. Resolve the packaged executable through Tauri's resource/sidecar mechanism; never search PATH for Python.
2. Spawn a fixed executable with a fixed argument list and no shell.
3. Keep stdin, stdout and stderr separate; stdout is protocol-only.
4. Enforce a maximum request and response frame size (initially 1 MiB each).
5. Parse newline-delimited JSON with bounded buffering; reject malformed UTF-8, duplicate keys, unknown versions and mismatched request IDs.
6. Serialize in-flight request/response calls or implement a tested request-ID multiplexer.
7. Perform a startup handshake that reports protocol and application versions.
8. On shutdown, stop accepting UI calls, request graceful sidecar shutdown, wait a bounded interval, then terminate and reap the child if needed.
9. Detect unexpected child exit, fail pending calls clearly, and permit a deliberate restart policy without silently duplicating a chat turn.
10. Never put credentials or sensitive user content in command-line arguments or logs.

The Python sidecar entry point must:
- Resolve data/config paths from trusted host startup arguments or OS app-data APIs, not from WebView payloads.
- Create `HostRuntime.from_settings(...)` once.
- Process one JSON line per request and emit one JSON line per response.
- Keep stdout clean from logging, tracebacks and progress output.
- Close the host and streams on EOF or an explicit shutdown request.
- Reject overlong lines before parsing and handle malformed input without terminating the process unexpectedly.

## Packaging and resource implications

Tauri supports bundling external binaries as sidecars, including Python applications packaged into executables. Build outputs are target-triple-specific. This aligns with the fresh-install requirement, but it does not prove the packaged Python binary is small, fast to start, reproducible or license-clear.

The next proof-of-fit should compare:
- PyInstaller one-folder vs one-file packaging for the standard-library runtime
- Cold start, warm start, idle RAM and packaged size
- Startup/shutdown behavior and child cleanup on Windows
- Antivirus/SmartScreen behavior and signing requirements
- Exact Python runtime and PyInstaller license/notice inventory
- Whether the Tauri shell plugin is needed or direct Rust process APIs provide a narrower surface

Do not bundle Node.js or Python development tools. Node/npm/Rust remain build-time tools only. WebView2 is an OS runtime prerequisite already present in the user's earlier Windows preflight, but fresh-install packaging must still document and validate its installation/recovery path.

## Alternatives considered

| Option | Decision | Reason |
|---|---|---|
| Tauri + Python sidecar over private stdio | **Recommended first proof** | Reuses tested Python host, no listener, no system Python when frozen |
| Tauri + Windows named pipe | Deferred | Useful for multiple clients; DACL/logon-SID/network protections add work |
| Tauri + localhost HTTP/TCP | Rejected for first slice | Unneeded network-facing endpoint and caller-authentication burden |
| Rewrite host runtime in Rust now | Deferred | High rewrite cost before desktop proof; revisit if sidecar cost or reliability is poor |
| Python HTTP server + browser UI | Rejected | Weakens the intended native host boundary and adds service exposure |

## Decision gates

This is not permission to start the production UI or ship a sidecar yet. Proceed to a small vertical proof only after:
- Rust/Cargo and the Windows native build toolchain are verified on the current development host.
- The exact Tauri v2 and shell-plugin versions are pinned and licensed.
- A minimal Python sidecar can be frozen and launched from Rust without PATH dependencies.
- The stdio bridge passes framing, concurrency, cancellation, child-crash and shutdown tests.
- The Tauri capability configuration has a reviewed allowlist and no direct WebView shell execution.

If these gates fail, revisit a Rust-native host or a deliberately secured local IPC transport with measured evidence.

## Sources

- Tauri IPC model and serialized command/event messaging: https://v2.tauri.app/concept/inter-process-communication/
- Tauri capability scoping and security boundaries: https://v2.tauri.app/security/capabilities/
- Tauri security trust boundaries: https://v2.tauri.app/security/
- Tauri external binaries / sidecar packaging and Rust spawn/write example: https://v2.tauri.app/develop/sidecar/
- Microsoft named-pipe security descriptors, default ACL and logon SID guidance: https://learn.microsoft.com/en-us/windows/win32/ipc/named-pipe-security-and-access-rights
- Microsoft named pipes and remote accessibility warning: https://learn.microsoft.com/en-us/windows/win32/ipc/named-pipes


## Addendum — two independent desktop surfaces over one shared core (3 December 2026)

The desktop shell must host **two distinct Tauri windows/surfaces**, not one window with an embedded overlay panel:

- `main`: HLNA Desktop, the full workspace.
- `helena-overlay`: the compact always-on-top Helena companion.

Each window has its own visibility, focus, z-order, size and position state and an independently managed close/hide lifecycle. Closing either window does not terminate the Rust host or Python sidecar while the other surface or a background task still needs them. An explicit app-wide quit coordinates shutdown of both windows and then the shared backend.

Both surfaces call the same Rust host and the same Python `HostRuntime`/sidecar instance. They therefore share model/provider sessions, conversations, memory, tools, settings and permission decisions. Do not spawn one sidecar or model runtime per window. Rust remains the authority for caller-window identity, command allowlists, permissions and lifecycle; overlay presence must not confer extra authority. If the chosen Tauri architecture cannot safely keep the host alive with either window closed, use a small Rust-owned tray/background host or equivalent lifecycle owner rather than coupling backend lifetime to the main window.

The first Tauri proof should establish:
1. Both windows can be created and independently shown/hidden/closed/reopened.
2. Closing the main window leaves the overlay and shared core usable; closing the overlay leaves the main app usable.
3. A conversation/model state change made through one surface is observable through the other.
4. The sidecar is started once, reused, and shut down only after explicit app exit or no remaining owner/work.
5. Each window receives only its declared Tauri capabilities and typed commands; no generic shell or process-spawn API is exposed to either WebView.
6. App-wide shutdown closes both windows and gracefully stops/reaps the sidecar with bounded forced cleanup.

The overlay's always-on-top, drag, resize, click-through, position persistence and animation are presentation behaviors; they do not create a separate assistant backend. Microphone/listening and screen awareness remain independently permissioned, visibly indicated and off by default. Reduced-motion and high-contrast/low-transparency fallbacks are mandatory.

The detailed product requirements and staged proof are in [DUAL_SURFACE_DESKTOP_AND_HELENA_OVERLAY.md](DUAL_SURFACE_DESKTOP_AND_HELENA_OVERLAY.md).


## Packaging research update — Windows-first runtime (3 December 2026)

### Findings from the current HLNA source tree

The implemented sidecar dependency closure is currently entirely within the Python standard library. The entry point imports the host composition root, command router, chat, provider, security, storage and calculator modules; those modules use standard-library facilities such as sqlite3, urllib, threading, json, pathlib and dataclasses. No third-party Python runtime package is currently required by this source closure. This is a source inspection finding, not yet a clean-room import or executable test.

That changes the packaging trade-off: adding PyInstaller now would introduce a build-time dependency and bootloader/tooling surface solely to freeze code that currently has no third-party Python dependencies.

### Preferred Windows proof: official CPython embeddable distribution

For the first Windows packaging experiment, prefer the official CPython 3.14.10 Windows embeddable distribution over PyInstaller one-file/one-folder. Python 3.14.10 is the pinned current stable bugfix/security release used by the staging proof:

- It is explicitly intended to be embedded with another application and is isolated from user Python installations, environment variables, registry settings and installed packages.
- It includes the interpreter and precompiled standard library, while excluding pip, Tcl/Tk and documentation that HLNA does not need.
- The app can carry the HLNA Python source as a versioned application archive and set the embeddable ._pth search path explicitly. Do not enable site or pip.
- Rust must launch the interpreter using a fixed, reviewed argument vector (interpreter flags, fixed module/script entry point, then trusted app-data path). The WebView must never influence the executable, flags, module path or data directory.
- Rename the interpreter executable only if a Windows proof confirms CPython still resolves the matching DLL and ._pth files correctly; otherwise keep the official name and make the fixed resource path explicit.
- The CPython embeddable package does not include the Microsoft C Runtime; the application installer must provide it. Tauri bundler 2.10.0+ supports bundling Visual C++ runtime DLLs into Windows MSI and NSIS installers through bundle.windows.bundleVCRuntime. HLNA now enables this setting and pins Tauri CLI 2.12.1 for the Windows installer proof. The exact installer DLL inventory and redistribution terms still need to be checked, followed by clean-machine validation of the Universal CRT and WebView2 prerequisites. Sources: https://docs.python.org/3.13/using/windows.html#the-embeddable-package and https://v2.tauri.app/reference/config/#bundlevcruntime
- Include the applicable PSF license and third-party notices from the exact downloaded distribution. Pin an exact supported CPython security release and verify its official SHA-256 before staging. The selected x64 archive is https://www.python.org/ftp/python/3.14.10/python-3.14.10-embeddable-amd64.zip with SHA-256 b553e7dac884469b40e0740bb527271c3378f700b427e0485835f1bb6424361c.

The official Python documentation describes this package as an application-local embedded runtime and documents its isolation, omitted components and C-runtime responsibility: https://docs.python.org/3.14/using/windows.html#the-embeddable-package

### Why PyInstaller is not the default

PyInstaller remains a viable fallback if an executable wrapper materially improves deployment or if the runtime later gains dependencies that make the embeddable layout impractical. Its current published licensing model is GPL-2.0-or-later with a bootloader exception, and its documentation says generated bundles may be distributed under the application's chosen licence subject to dependency licences. That is not an automatic licence problem, but it adds another build tool and an additional licence/provenance record without a demonstrated need today: https://www.pyinstaller.org/en/stable/license.html

Do not add PyInstaller to the runtime dependency set merely to satisfy Tauri's word “sidecar”: Tauri can bundle target-specific external binaries and resources, and the Rust host can launch a packaged interpreter directly. Tauri's external-binary documentation confirms target-triple-specific packaging: https://v2.tauri.app/develop/sidecar/

### Required implementation proof before choosing

1. Add a fixed-argument spawn API to the Rust bridge while preserving the existing safe spawn convenience API and never invoking a shell.
2. Build a Windows staging script that downloads a pinned official embeddable archive, verifies SHA-256, extracts only required runtime files, builds a deterministic HLNA source archive, and writes the restrictive ._pth file.
3. Add a machine-readable runtime manifest containing exact Python version, source URL, archive hash, target triple, file hashes, licence/notice paths and inclusion decisions. Fail staging if a file is unmapped or has a review status.
4. Test launch from a path containing spaces and non-ASCII characters, with Python removed from PATH and with hostile Python environment variables set. Confirm the process uses only the packaged runtime.
5. Exercise readiness, all existing IPC tests, malformed/oversized frames, parent shutdown, child crash and cleanup using the actual packaged interpreter.
6. Measure staged size, cold/warm startup and idle memory on Windows. Compare with a PyInstaller proof only if a measurable reason remains.
7. Verify the Microsoft C runtime path on a clean Windows image and document WebView2 recovery/prerequisite behavior.
8. Do not yet claim Linux packaging: choose and validate a separate target-specific Linux runtime artifact when Linux becomes an active delivery target. Never reuse the Windows interpreter package.

### Status

**Decision:** CPython embeddable distribution is the preferred Windows-first proof; PyInstaller is retained as a measured fallback.  
**Not yet done:** no runtime archive downloaded, no hash pinned, no staging script, no executable bundle, no installer, no packaged-process test, no startup/size benchmark and no fresh-machine runtime test. The backend therefore remains intentionally offline in the current desktop shell until this gate passes.


## Implementation update — embedded Windows runtime proof (3 December 2026)

The Windows host now launches the official CPython embeddable runtime directly rather than expecting a custom frozen executable. The trusted Rust host uses a compile-time argument vector: `-I -S -B -m hlna.app.sidecar`; the bridge appends only its trusted app-data path. No shell is involved and WebView arguments cannot select the executable or Python module.

The staging script pins **CPython 3.14.10 x64** from the official Python release manifest:
- Archive: `https://www.python.org/ftp/python/3.14.10/python-3.14.10-embeddable-amd64.zip`
- SHA-256: `b553e7dac884469b40e0740bb527271c3378f700b427e0485835f1bb6424361c`
- Target: `x86_64-pc-windows-msvc`
- Runtime source: `src/hlna`, packaged as `hlna-runtime.zip`
- Python search path: `python314.zip`, runtime directory, `hlna-runtime.zip`
- Interpreter flags: isolated mode, no site initialization, no bytecode writes.

CPython 3.14.10 is selected because it is a current stable bugfix/security release with an official Windows embeddable package. Python's own documentation describes the package as an application-oriented minimal distribution, isolated from the user's environment, with precompiled standard library and no pip/Tcl-Tk/documentation. It also documents the intended use of a private runtime inside another application: https://docs.python.org/3.14/using/windows.html#the-embeddable-package

The official Windows release manifest identifies the exact x64 embeddable package URL and SHA-256: https://www.python.org/ftp/python/3.14.10/windows-3.14.10.json

The Windows staging script now:
1. Downloads the pinned official archive and rejects a hash mismatch.
2. Verifies the required interpreter, DLL, standard-library archive, ._pth file and Python licence notice.
3. Builds a stable HLNA source archive and rewrites the ._pth search path without enabling site or pip.
4. Emits a machine-readable runtime manifest with hashes for every staged file.
5. Copies the runtime to a temporary path containing spaces and Unicode and launches it with hostile Python environment variables and an empty PATH.
6. Confirms the sidecar readiness handshake and clean EOF shutdown without invoking system Python.

The Rust bridge has a host-authored argument-vector spawn method while retaining the original spawn API. The Windows Tauri bundle includes the staged runtime resource directory. Linux continues to compile/test the desktop host but does not yet package a Python runtime.

**Still outstanding:** run the new Windows staging/smoke test in CI; validate the exact packaged child through the Rust bridge (rather than only a direct process smoke test); measure runtime size/startup/idle memory; validate the Microsoft C runtime and WebView2 behavior on a clean Windows image; then build and inspect NSIS/MSI installers. No installer or user-machine validation is claimed yet.


## Windows installer proof — Visual C++ runtime inclusion

The embeddable Python package does not include the Microsoft C Runtime, so a fresh-machine installer must provide it. Tauri's bundler added `bundle.windows.bundleVCRuntime` support in 2.10.0 to copy the Visual C++ runtime DLLs alongside Windows MSI and NSIS installers. HLNA now sets this option to `true` and the Windows CI workflow invokes the pinned Tauri CLI 2.12.1 to build both installer formats after staging the CPython runtime.

This is a packaging proof, not yet a clean-machine acceptance test. Inspect the generated MSI/NSIS contents for the required runtime DLLs and notices, verify the installed application starts on a clean Windows image without a preinstalled Visual C++ Redistributable, and validate the WebView2 bootstrap/recovery path before release.
