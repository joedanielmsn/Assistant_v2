# HLNA — next engineering batch

**Repository:** `joedanielmsn/Assistant_v2`  
**Working branch:** `integration/row-bot-v5.4.0`  
**Latest milestone commit:** persistent settings and IPC command boundary (CI validation in progress).

## Implemented; awaiting final CI rerun

- Default-deny capability broker and audit sink.
- Loopback-only Ollama REST adapter, SQLite conversation persistence and chat orchestration.
- Host composition root, bounded background streaming, cooperative cancellation and safe deferred shutdown.
- Versioned request/event contracts.
- Persistent non-secret host preferences with schema versioning, schema-0 migration, strict validation and atomic replacement.
- Strict transport-neutral IPC command router with explicit allowlist, envelope/version checks, duplicate-key rejection, request and text limits, bounded stream registry and structured errors.
- Mocked tests for settings round trips/migration, malformed settings, IPC validation, command behavior, event polling, timeouts and invalid Unicode.

## Current validation

The prior run passed 66/66 tests on Windows and Linux. Final review added one settings numeric-boundary test and one invalid-Unicode IPC test; the next CI run should execute **68 tests** on each platform.

## Next milestone

1. Design the Windows desktop shell around the IPC contract without exposing the router as an unauthenticated network service.
2. Establish the desktop process boundary and authenticated local IPC transport before wiring UI actions.
3. Add a Windows-only launch/close/chat/persistence smoke test with local Ollama when the user's machine is needed.
4. Continue Row-Bot evidence gates in parallel: staged payload hashes/provenance, dependency-license reconciliation, install telemetry removal and Windows automation replacement.
5. Keep optional agents, MCP, voice, browser/computer use and broad integrations disabled until dependency and permission boundaries are proven.

No desktop UI, authenticated IPC transport, OS sandbox, live Ollama test, installer or resource benchmark is claimed in this milestone. CachyOS/Linux native integration remains deferred.
