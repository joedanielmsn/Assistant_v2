# Windows Development Setup

**Current platform:** Windows only. The previous CachyOS environment is not available, so all immediate development and proof-of-fit work is planned and scripted for Windows. Linux/CachyOS remains a future target and is not considered validated by Windows work.

## 1. Two different prerequisite sets

Do not confuse building HLNA from source with installing HLNA as an end user.

### Developer prerequisites

The pinned Row-Bot v5.4.0 frontend declares:

- Node.js `>=24.15.0 <25`; use **Node v24.15.0** for a reproducible build.
- npm `>=11 <12`; use npm 11.x.
- Python `>=3.12,<3.14` for the application environment.
- Astral uv for locked Python dependency management; the upstream CI workflow pins uv 0.13.8.

The upstream Windows installer builder adds these requirements:

- Python **3.13.2** by default.
- Visual Studio Build Tools with the **C++ x64** workload, because it compiles the native Row-Bot launcher and server.
- Inno Setup 6 to compile the installer.
- Node **v24.15.0 exactly**; the PowerShell builder checks the exact version.

These are build-machine requirements. They are not prerequisites for someone installing the published Windows application.

### End-user prerequisites

The published upstream Windows installer is designed to install per-user without administrator rights and bundles its Python runtime and application dependencies. Node, Python, Git, uv, Visual Studio and Inno Setup should not be required on the user's machine.

WebView2 remains a clean-install gate: the app's pywebview renderer depends on the Microsoft Edge WebView2 Runtime. Windows 11 includes it, but HLNA must still detect it rather than assume it exists. Microsoft's documented 64-bit detection keys are `HKLM\\SOFTWARE\\WOW6432Node\\Microsoft\\EdgeUpdate\\Clients\\{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}` and `HKCU\\Software\\Microsoft\\EdgeUpdate\\Clients\\{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}`; read the `pv` version and accept a non-zero installed version from either per-machine or per-user location. The preferred online deployment is the Evergreen Bootstrapper (approximately 2 MB). Microsoft states that a non-elevated bootstrapper install is per-user, which fits HLNA's no-admin installer goal. For offline installs, the Evergreen Standalone Installer can be bundled as an optional offline payload; it is substantially larger. Avoid Fixed Version unless a measured compatibility requirement justifies carrying a separate runtime copy (Microsoft documents Fixed Version binaries as over 250 MB). See [Microsoft's WebView2 distribution guide](https://learn.microsoft.com/microsoft-edge/webview2/concepts/distribution).

Ollama is optional. The first-run flow should detect an existing local Ollama endpoint and otherwise offer a clear, explicit setup path. Do not download a large model automatically.

The optional WhatsApp bridge provisions its own Node v22.15.0 runtime and npm packages only when that channel is activated; this is separate from the Node v24.15.0 frontend build toolchain. Its dependency lock includes GPL-3.0 `libsignal` and LGPL-3.0-or-later Sharp/libvips components. HLNA must keep this channel disabled until explicitly enabled and complete a separate licence/distribution review before shipping or provisioning it.

## 2. Run the repository preflight

From the Assistant_v2 repository root, open PowerShell and run:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\windows-preflight.ps1
```

This checks the source-development toolchain and initializes the audit-only Row-Bot submodule at the exact pinned commit. It does not install software, change system settings, or build the application.

When preparing to build the full Windows installer, also run:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\windows-preflight.ps1 -ForInstaller
```

The second mode additionally checks for Visual Studio C++ Build Tools and Inno Setup.

The script checks Git and initializes the pinned audit submodule, exact Node/npm/uv versions, Python via the Windows launcher, WebView2 Evergreen Runtime via both per-machine and per-user registry locations, and the `python` command on PATH. In installer mode it additionally checks MSVC C++ Build Tools, Inno Setup 6, exact Python 3.13.2 and Tcl/Tk importability. It deliberately fails on mismatched versions rather than silently changing the lockfile environment. Resolve the reported versions before running the build. Static review note: the current preflight does not verify WebView2, the `python` command expected by the installer builder, or Tcl/Tk importability; passing preflight is not proof that the full installer prerequisites are satisfied. These checks remain part of the next preflight improvement.

## 3. Current source boundary

The submodule at `upstream/row-bot` is pinned for inspection only. No upstream application source has been copied into HLNA's own application tree yet. Do not start an HLNA release build from it until the remaining dependency/asset licence review, no-telemetry changes, CUA replacement, and proof-of-fit gates are complete.

## 4. First Windows proof-of-fit (small, not a broad test cycle)

Once the source and dependencies are ready, the minimum useful check is:

1. Build the pinned frontend and launch the upstream app on Windows.
2. Connect to an existing local Ollama instance, if available, without downloading a model automatically.
3. Complete one ordinary chat and reopen its saved session.
4. Exercise one harmless read-only tool through the permission path.
5. Confirm exact-action approval, explicit denial, and cancellation.
6. Confirm no install-count or CUA/PostHog telemetry is emitted.
7. Observe idle CPU/RAM and active inference behaviour; do not claim performance fit from architecture alone.

The full installer is a later gate. First prove the application runs from the pinned source with the least setup effort.

For the WebView2 gate, test both the normal case (runtime already installed) and a clean Windows image where it is absent. Confirm the installer detects both per-user and per-machine installations, downloads and installs the Evergreen Runtime only when needed, and handles a failed/offline bootstrapper with a clear recovery path. Do not silently require administrator elevation.

## 5. Deferred Linux work

Keep Linux support in the architecture and release plan. Do not ask the user to run Linux commands or claim CachyOS/KDE Wayland compatibility until a Linux environment is available for real validation.
