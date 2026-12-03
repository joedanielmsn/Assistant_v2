# HLNA Rust sidecar bridge proof

A small, Tauri-independent Rust process bridge validates the native parent/child boundary before adding a WebView.

- Starts a fixed executable directly with std::process::Command; no shell.
- Passes only the trusted --data-dir argument.
- Keeps stdin/stdout/stderr separate; stderr is inherited for diagnostics.
- Requires the version-1 readiness handshake.
- Reads newline-delimited stdout frames with a strict 1 MiB bound.
- Serializes requests and verifies response IDs.
- Fails closed and kills the child on malformed responses, EOF or timeout.
- Sends EOF for graceful shutdown and force-terminates after a bounded wait.
- Does not expose executable paths, process controls or arbitrary commands to a WebView.

Run:

    cargo test --manifest-path .\desktop\host\Cargo.toml
    cargo fmt --manifest-path .\desktop\host\Cargo.toml -- --check

The sidecar-fixture binary is a test helper, not a production sidecar. This crate
does not yet include Tauri, a frozen Python executable, installer configuration,
a UI, or a production restart policy.
