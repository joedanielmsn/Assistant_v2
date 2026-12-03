# HLNA host runtime and application facade

**Status:** Implemented; Windows validation pending.  
**Dependencies:** Python standard library only.  
**Ownership:** Original HLNA host code; no Row-Bot application code imported.

## Composition

`hlna.app.HostRuntime` is the first composition root. It owns and wires:

- SQLite conversation storage at `conversations.sqlite3`
- Append-only capability audit storage at `capability-audit.sqlite3`
- An exact-match policy engine and capability broker
- A loopback-only Ollama client (unless a separately reviewed client is injected by trusted host code)
- Chat orchestration and the bounded calculator capability

The default policy allows only `calculator.evaluate` at READ risk. All other tools and operations remain default-deny. Supplying an explicit policy replaces the default; it does not merge with it. No approval UI is exposed by this facade.

## Application facade

The host exposes provider health and model listing, conversation create/list/history, streamed chat replies, and calculator evaluation. It owns the SQLite and audit connection lifetimes and supports idempotent close/context-manager use.

Provider requests and chat iteration are synchronous. A desktop/UI integration **must consume `stream_reply()` on a worker thread**, never on its UI or event-loop thread. Closing the returned iterator closes the provider response, but cannot guarantee interruption of a currently blocked socket read or immediate server-side cancellation. Host shutdown should therefore occur after active chat workers have been asked to stop.

## Data and security boundaries

Conversation history is plain text in a local SQLite database and is not encrypted by this slice. Audit rows omit raw action arguments and targets. The broker is a trusted-host authorization boundary, not an OS sandbox. Shell execution, arbitrary code, filesystem tools, plugins and MCP remain disabled.

The default calculator policy is deliberately narrow and applies only to a pure arithmetic evaluator. It is not a precedent for allowing future tools automatically.

## Validation

Run on Windows with Python 3.13:

```powershell
Set-Location "$HOME\\Projects\\Assistant_v2"
git pull --ff-only origin integration/row-bot-v5.4.0
$env:PYTHONPATH = "src"
py -3.13 -m unittest discover -s tests/unit -v
git status --short --branch
```

The host integration tests use a temporary directory and a mocked provider; they do not require Ollama or model downloads.
