# Python sidecar stdio protocol

**Status:** Implemented as a host-side protocol entry point; Rust/Tauri integration pending.  
**Protocol version:** 1  
**Dependencies:** Python standard library only.

## Process contract

Run the sidecar as a fixed executable with the trusted per-user data directory:

```text
hlna-sidecar --data-dir <trusted-app-data-directory>
```

The process constructs `HostRuntime.from_settings(data_dir, data_dir / "settings.json")` once. It does not accept a provider URL, executable, arbitrary command, shell string or tool configuration from the WebView.

The first stdout line is a readiness handshake:

```json
{"kind":"ready","protocol_version":1}
```

After readiness, the sidecar reads one UTF-8 JSON request per stdin line and writes one compact JSON response per stdout line. The existing versioned IPC envelope is unchanged. Standard output is reserved exclusively for handshake and protocol responses; diagnostic tracebacks go to stderr. Closing stdin signals graceful shutdown; the sidecar closes the host and exits.

## Framing and limits

- Maximum request frame: 1 MiB, including an optional newline.
- Maximum serialized response: 1 MiB.
- Oversized input is drained through its newline and rejected; the following request can still be processed.
- Invalid JSON produces a structured error and does not end the process.
- The Rust parent must buffer partial stdout reads and split on newlines; operating-system pipe reads do not promise one read per message.
- The Rust bridge must independently enforce frame limits, protocol version and request-ID matching.

The sidecar uses the existing router's 64 KiB text limit, 25-second maximum event wait and 64-entry stream registry. It does not open a socket, named pipe or other externally discoverable listener.

## Lifecycle

The Rust parent owns the process handle and is responsible for:
1. Starting the fixed packaged executable without a shell
2. Reading the readiness handshake with a startup timeout
3. Serializing request/response calls or implementing a tested request-ID multiplexer
4. Sending EOF on graceful application shutdown
5. Waiting for a bounded interval, then terminating and reaping a stuck child
6. Failing pending UI requests if the sidecar exits unexpectedly

The sidecar owns the Python `HostRuntime` and its SQLite/provider resources. It closes the host on EOF or process-level exceptions. A blocked synchronous provider socket read may delay host cleanup; the parent timeout remains the final process-lifecycle bound.

## Trust boundary

This is a private parent/child channel, not a network service and not authentication against a compromised same-user process. The executable path and data directory must be selected by Rust, not by WebView content. Do not grant the WebView direct shell-plugin process execution. Keep the Tauri command surface explicit and narrow.

## Validation

Unit tests use in-memory stdin/stdout streams and a temporary SQLite host. They verify handshake, request/response, EOF cleanup, oversized-frame draining, malformed-request recovery and response-size limits. They do not prove frozen-binary startup, Rust integration, live Ollama behavior or Windows installer behavior.
