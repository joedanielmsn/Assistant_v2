# HLNA host runtime and application facade

**Status:** Implemented; Windows validation pending.  
**Dependencies:** Python standard library only.  
**Ownership:** Original HLNA host code; no Row-Bot application code imported.

## Composition

`hlna.app.HostRuntime` is the composition root. It owns and wires:

- SQLite conversation storage at `conversations.sqlite3`
- Append-only capability audit storage at `capability-audit.sqlite3`
- An exact-match policy engine and capability broker
- A loopback-only Ollama client (unless a separately reviewed client is injected by trusted host code)
- Chat orchestration, bounded background streaming and the calculator capability

The default policy allows only `calculator.evaluate` at READ risk. All other tools and operations remain default-deny. Supplying an explicit policy replaces the default; it does not merge with it. No approval UI is exposed by this facade.

## Application facade

The host exposes provider health and model listing, conversation create/list/history, background chat start/cancel, and calculator evaluation. Chat is started with a versioned `ChatStartRequest`; the returned `ChatStreamHandle` provides bounded events without exposing the provider iterator to the UI. `ChatCancelRequest` is the versioned cancellation DTO. See `BACKGROUND_STREAMING_AND_IPC_CONTRACTS.md` for event ordering and payload shape.

Blocking provider reads run on bounded daemon worker threads, not the UI thread. The default is two concurrent streams with 64 queued delta events per stream. A slow consumer applies backpressure. Cancellation is cooperative and cannot forcibly interrupt a synchronous socket read already in progress.

## Lifecycle

`HostRuntime.close()` stops new work, requests cancellation and waits up to the configured shutdown timeout. It returns whether all workers stopped. If a provider read remains blocked, SQLite resources are deliberately kept open until the final worker exits, then closed automatically. This avoids closing the database underneath an active chat operation.

## Data and security boundaries

Conversation history is plain text in a local SQLite database and is not encrypted by this slice. Audit rows omit raw action arguments and targets. The broker is a trusted-host authorization boundary, not an OS sandbox. Shell execution, arbitrary code, filesystem tools, plugins and MCP remain disabled.

The default calculator policy is deliberately narrow and applies only to a pure arithmetic evaluator. It is not a precedent for allowing future tools automatically. The versioned DTOs are serialization contracts, not an IPC security boundary; a future desktop transport must validate callers and payloads independently.

## Validation

The integration tests use temporary databases and mocked provider streams; they do not require Ollama or model downloads.

```powershell
Set-Location "$HOME\\Projects\\Assistant_v2"
git pull --ff-only origin integration/row-bot-v5.4.0
$env:PYTHONPATH = "src"
py -3.13 -m unittest discover -s tests/unit -v
git status --short --branch
```
