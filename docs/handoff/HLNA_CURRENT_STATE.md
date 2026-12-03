# HLNA — Current State and Next Engineering Priorities

**Snapshot date:** 3 December 2026  
**Canonical repository:** `joedanielmsn/Assistant_v2`

## Executive state

HLNA has progressed through its Rust/Tauri host, Python sidecar, shared conversation backend, model profiles, desktop chat and Helena Overlay work. CI has validated substantial Windows/Linux compile and protocol paths, and a corrected Windows installer artifact was produced.

**The product is not yet confirmed usable on the user's Windows machine.** The user reported that the backend was offline and the app could not be used. A Windows resource-path defect was found and fixed in PR #4; a replacement installer was built. The user still needs to confirm the replacement install and runtime behavior. Treat the offline backend as the top priority until a real chat succeeds.

## Confirmed project facts

- Canonical repository only: `joedanielmsn/Assistant_v2`.
- Main development line: `integration/row-bot-v5.4.0`; `main` is intended to stay synchronized.
- Windows is the only currently available user platform; Linux/CachyOS is deferred.
- Tauri v2 + Rust host, React/TypeScript UI, bundled CPython sidecar and Ollama-first local inference.
- Desktop and Helena Overlay are separate surfaces sharing one backend and data store.
- User wants stronger Focused model profile and a lighter Gaming profile, with model assignment based on locally installed models.
- User has explicitly asked to stop model benchmarking and proceed with product engineering.

## Recent merged PRs

| PR | Scope | Status |
|---|---|---|
| [#2](https://github.com/joedanielmsn/Assistant_v2/pull/2) | Host-owned model profiles and lifecycle | Merged |
| [#3](https://github.com/joedanielmsn/Assistant_v2/pull/3) | Interactive Helena Overlay | Merged |
| [#4](https://github.com/joedanielmsn/Assistant_v2/pull/4) | Correct Windows bundled Python resource path | Merged |

Inspect their actual diffs and resulting source before making further assumptions.

## Replacement installer

- Workflow run: `47115315840`
- Artifact: `hlna-windows-installers`
- Artifact ID: `15726126943`
- Download: https://github.com/joedanielmsn/Assistant_v2/actions/runs/47115315840/artifacts/15726126943
- Preferred package: NSIS `HLNA_0.1.0_x64-setup.exe`
- Install over the existing app; the earlier installer had a resource-path defect.

The fixed expected interpreter path is:
`%LOCALAPPDATA%\HLNA\resources\python\python.exe`

Previous user diagnostic found this executable and Python 3.14.10 at that path, but the app was still failing before the path fix. No post-replacement user confirmation is recorded.

## Highest-priority engineering task: prove end-to-end chat

Trace and verify every boundary:

1. Installed Tauri resource directory exists and contains the staged runtime/source archive.
2. Rust resolves the exact packaged Python path.
3. Rust starts Python with fixed, trusted arguments and trusted data directory.
4. Sidecar emits the expected readiness frame within timeout.
5. Sidecar protocol request/response succeeds through the same SidecarClient used by the app.
6. Host status correctly reflects sidecar state.
7. Ollama loopback health and installed-model discovery work.
8. Chat request selects the active profile's assigned installed model.
9. Stream events reach the correct frontend window.
10. Cancellation and completion release stream state.
11. Conversation and messages persist and reload.
12. Shutdown reaps the child process and does not leave duplicate runtimes.

Add tests around the actual packaged Windows layout and preserve CI evidence. A successful unit test or Tauri compile alone is not end-to-end proof.

## Evidence boundaries

- Windows/Linux GitHub Actions workflows passed for host and backend paths described in the master context.
- CPython staged-runtime protocol test passed in CI.
- CI payload/startup/idle-memory values are not user-device performance guarantees.
- No verified post-fix local Windows app launch/chat/persistence result.
- No verified clean-machine WebView2/Universal CRT install result.
- No confirmed full licensing clearance or upstream source adoption.
- No validated CachyOS/Linux native runtime.

## User's preferred collaboration style

- Work autonomously in meaningful batches.
- Keep progress summaries short and group any required PowerShell commands.
- Ask only for information that cannot be obtained from source, CI or diagnostics.
- Do not repeat model benchmarks unless a concrete engineering need arises.
- Do not ask the user to perform local validation until a complete candidate build and a single grouped test batch are ready.
