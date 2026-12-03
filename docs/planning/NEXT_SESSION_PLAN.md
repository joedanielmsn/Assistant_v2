# HLNA — next engineering batch

**Working branch:** `integration/row-bot-v5.4.0`  
**Foundation direction:** Row-Bot v5.4.0 remains audit-only; the runtime path is HLNA-owned.  
**Latest Windows validation:** 42/42 unit tests passed on Python 3.13 (2026-12-03).

## Implemented and awaiting Windows validation

- Capability broker with exact-match, default-deny policy and append-only audit.
- Loopback-only standard-library Ollama adapter.
- SQLite conversation persistence and streaming chat orchestration.
- Bounded calculator routed through the broker.
- Host composition root and application facade.
- Background chat workers with bounded event buffers, concurrency caps, cooperative cancellation and deferred-safe shutdown.
- Versioned request/event contracts for the future desktop boundary.
- Mocked integration tests for worker behavior, backpressure/capacity, cancellation and lifecycle cleanup.

## Current validation target

This batch adds ten tests. Expected complete suite: **52 tests**.

```powershell
Set-Location "$HOME\\Projects\\Assistant_v2"
git pull --ff-only origin integration/row-bot-v5.4.0
$env:PYTHONPATH = "src"
py -3.13 -m unittest discover -s tests/unit -v
git status --short --branch
```

## Following milestone

1. Add persistent, versioned host configuration with explicit schema migrations and no secret storage.
2. Define a transport-neutral IPC command router that accepts only versioned DTOs, validates payload sizes, and exposes an explicit allowlist of operations.
3. Build the first Windows desktop shell only after the IPC boundary and host lifecycle are stable.
4. Complete Row-Bot adoption gates: staged asset hashes/provenance, dependency-license reconciliation, outbound request audit, and Windows CUA isolation. Do not import Row-Bot application code until those gates pass.
5. Add live Ollama validation and resource measurements when the user's Windows environment is available; no such checks are claimed yet.

Linux/CachyOS remains a later target. No OS sandbox, live provider test, model download, or resource benchmark is claimed.
