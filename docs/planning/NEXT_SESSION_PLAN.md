# Next engineering batch — HLNA

**Working branch:** `integration/row-bot-v5.4.0`  
**Foundation direction:** Row-Bot v5.4.0 remains audit-only; HLNA's first runtime path is original, narrow host code.  
**Current validated components:** capability broker (11 tests), Ollama transport (7 tests), SQLite conversation store (6 tests).  
**Next validation target:** chat orchestration and brokered calculator, followed by the complete unit suite.

## Implemented in the current batch

- Chat orchestration joins the local provider adapter to SQLite history.
- A user message is persisted before provider startup; assistant text is committed only on a completion event.
- Streaming iterator closure releases the response; partial assistant text is not persisted as a completed turn.
- Same-conversation turns are serialized within one service instance.
- A bounded arithmetic capability routes through the capability broker and uses a restricted AST evaluator rather than `eval`.
- Both features use only the Python standard library and are covered by focused unit tests.

## Windows validation

```powershell
Set-Location "$HOME\\Projects\\Assistant_v2"
git pull --ff-only origin integration/row-bot-v5.4.0
$env:PYTHONPATH = "src"
py -3.13 -m unittest discover -s tests/unit -v
git status --short --branch
```

Expected: 37 tests (24 existing, 6 chat-service tests and 7 calculator tests). No package install, model download or machine setting change is required.

## Next larger batch after validation

1. Add a host composition root that creates the SQLite store, audit sink, policy engine, Ollama client, chat service and calculator capability with explicit paths and safe defaults.
2. Add a small application-facing facade for health/model listing and conversation operations, keeping blocking provider reads off the UI thread.
3. Add bounded host lifecycle and shutdown semantics, including deterministic closure of streams and SQLite connections.
4. Add focused integration tests with a mocked provider and temporary database; avoid introducing a web framework or desktop UI before the host contract stabilizes.
5. In parallel, finish the source/payload adoption gates: exact staged asset hashes and provenance, licence reconciliation, outbound request audit, and Windows-specific CUA isolation design. Do not import Row-Bot application code until those gates pass.

No live Ollama, desktop UI, OS sandbox, or resource benchmark is claimed by this batch.
