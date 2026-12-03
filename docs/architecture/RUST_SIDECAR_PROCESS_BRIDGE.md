# Rust sidecar process bridge proof

**Status:** Implemented and validated in Windows/Linux GitHub Actions.  
**Scope:** Prove the native parent/child process and bounded JSONL transport before adding Tauri commands or UI.

## What is implemented

The desktop/host crate uses Rust's standard process, I/O, thread and channel APIs plus serde_json for protocol parsing. It:

- launches a trusted-host-selected executable directly, without a shell, with only the trusted --data-dir argument;
- keeps stdin/stdout/stderr separate;
- reads stdout on a dedicated thread and applies a 1 MiB line limit before JSON parsing;
- validates the version-1 readiness handshake;
- serializes request/response exchanges and verifies protocol version, response shape and exact request ID;
- applies a caller-supplied timeout; on timeout or protocol failure it kills and reaps the child so a late response cannot corrupt the next exchange;
- closes stdin on shutdown, waits for a bounded grace period and force-terminates/reaps a stuck child;
- kills/reaps a still-running child on drop.

The mutable request API intentionally supports one in-flight request per sidecar. This avoids an untested multiplexer. The Python router's bounded chat.next_event operation remains the first streaming integration route.

## Security and failure boundaries

The executable and data directory are selected by the trusted Rust caller; neither is accepted from WebView input. No shell is involved. The test fixture is not a production sidecar. The bridge does not authenticate against a compromised same-user process or protect a compromised Rust host.

The stdout reader bounds each frame and drains no arbitrary response into memory. A malformed, oversized, mismatched or missing response fails the channel closed. Stderr is inherited rather than parsed as protocol. Request timeouts terminate the child because a delayed response would otherwise desynchronize a serialized channel.

## Validation

GitHub Actions passed on both Windows and Linux:
- Python 3.13 unit suite: 72/72 tests.
- Rust process bridge integration suite: 8/8 tests.

The Rust tests exercise real process startup, handshake validation, request/response matching, startup timeout, child crash, response timeout, oversized frames and forced shutdown. They do not yet prove the frozen Python executable, Tauri command/event integration, UI capability configuration, installer, live Ollama behavior, or resource footprint.

## Next gate

Add Tauri v2 around this bridge with a fixed bundled-sidecar path, a narrow command manifest and main-window-only capabilities. Then freeze the Python sidecar and measure Windows startup, shutdown, size and memory before deciding whether this process boundary is production-suitable.
