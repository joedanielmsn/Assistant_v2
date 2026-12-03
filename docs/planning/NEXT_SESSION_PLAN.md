# HLNA — next engineering batch

**Working branch:** `integration/row-bot-v5.4.0`  
**Foundation direction:** Row-Bot v5.4.0 remains audit-only; first runtime path is narrow HLNA-owned host code.  
**Latest Windows validation:** 37/37 unit tests passed on Python 3.13 (2026-12-03).

## Implemented

- Capability broker with exact-match, default-deny policy and append-only audit.
- Loopback-only standard-library Ollama adapter.
- SQLite conversation persistence.
- Streaming chat orchestration with per-conversation turn serialization.
- Bounded calculator routed through the capability broker.
- Host composition root and application facade wiring the above pieces.
- Host lifecycle and focused mocked-provider integration tests.

## Current validation target

The latest host-runtime batch adds five integration tests. Expected complete suite: **42 tests**. No model download or Ollama service is needed.

```powershell
Set-Location "$HOME\\Projects\\Assistant_v2"
git pull --ff-only origin integration/row-bot-v5.4.0
$env:PYTHONPATH = "src"
py -3.13 -m unittest discover -s tests/unit -v
git status --short --branch
```

## After validation

1. Add a host-managed background stream bridge with bounded buffering, cooperative cancellation and deterministic shutdown; retain the documented limitation that a blocked synchronous socket read cannot be forcibly interrupted safely.
2. Define stable UI/IPC request and event contracts before building the desktop shell.
3. Add host configuration persistence and schema migrations, while keeping secrets out of the configuration database.
4. Complete Row-Bot adoption gates: exact staged asset hashes and provenance, dependency-license reconciliation, outbound request audit, and Windows-specific CUA isolation design. Do not import Row-Bot application code until those gates pass.
5. Then progress toward the Windows desktop shell and packaging. Linux/CachyOS remains a later target.

No live Ollama test, UI integration, OS sandbox, or resource benchmark is claimed.
