# HLNA — next engineering batch

**Repository:** `joedanielmsn/Assistant_v2`  
**Working branch:** `integration/row-bot-v5.4.0`  
**Latest verified commit before this batch:** `d01c8826acc0cd8e657fa9cc19dc65fa8fcbe72f`

## Implemented; awaiting CI

- Default-deny capability broker and audit sink.
- Loopback-only Ollama REST adapter, SQLite conversation persistence and chat orchestration.
- Host composition root, bounded background streaming, cooperative cancellation and safe deferred shutdown.
- Versioned request/event contracts.
- Persistent non-secret host preferences with schema migration and atomic replacement.
- Strict transport-neutral IPC command router with an explicit command allowlist, envelope/version checks, payload limits and structured errors.
- Mocked tests for configuration migration, malformed settings, IPC validation, command behavior and chat event polling.

## Current validation

GitHub Actions is configured to run the complete Python 3.13 suite on Windows and Linux for both project branches. The previous milestone passed 52/52 on both platforms. This milestone adds eight configuration tests and six IPC tests; CI is the validation gate.

## Next milestone

1. Design the Windows desktop shell around the IPC contract without exposing the router as an unauthenticated network service.
2. Establish the desktop process boundary and authenticated local IPC transport before wiring UI actions.
3. Add a Windows-only launch/close/chat/persistence smoke test with local Ollama when the user's machine is needed.
4. Continue Row-Bot evidence gates in parallel: staged payload hashes/provenance, dependency-license reconciliation, install telemetry removal and Windows automation replacement.
5. Keep optional agents, MCP, voice, browser/computer use and broad integrations disabled until dependency and permission boundaries are proven.

No desktop UI, authenticated IPC transport, OS sandbox, live Ollama test, installer or resource benchmark is claimed in this milestone. CachyOS/Linux native integration remains deferred.
