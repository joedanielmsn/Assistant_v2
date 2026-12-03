# HLNA Ollama adapter — first transport slice

**Status:** implemented in HLNA-owned source; Windows execution pending.  
**Date:** 3 December 2026

## Scope

The adapter under `src/hlna/providers/ollama.py` uses only Python's standard library. It deliberately exposes three operations:

- `version()` — GET `/api/version`
- `list_models()` — GET `/api/tags`
- `chat_stream(model, messages, ...)` — POST `/api/chat` with explicit conversation history and streaming enabled

It defines small typed message, model, version and stream-event records, and separates transport, service and protocol errors. Chat roles are limited to system, user and assistant. No upstream Row-Bot code is imported or copied.

## Transport choice

The first implementation uses `urllib.request`, `http.client`'s response reader and the standard JSON library. This avoids adding a runtime dependency before the real application integration demonstrates a need for an async HTTP package.

The API client is synchronous and pull-based. A desktop host must run network reads outside its UI/event-loop thread (for example, in its existing worker/task boundary). The stream supports explicit `close()` and context-manager cleanup. Closing releases the client response, but this is not proof that a blocked socket read can always be interrupted immediately or that Ollama stops server-side generation. Do not claim either guarantee until verified against a live local service.

HLNA requests `think: false` by default so model-default reasoning does not consume the bounded response-token budget. A completed stream with no visible assistant text is reported as an error rather than a successful blank reply.

## Network/privacy boundary

- Default endpoint: `http://127.0.0.1:11434`.
- Only HTTP loopback addresses and `localhost` are accepted.
- Remote hosts, credentials in URLs, query/fragment components and URL paths are rejected.
- No cloud fallback, telemetry, automatic model download or outbound routing is implemented.
- Remote Ollama support requires a separately reviewed explicit configuration design; it is not enabled by this adapter.

## Deliberately excluded

Model downloads, tool/function calls, images, embeddings, cloud providers, model catalog heuristics, persistent chat history and UI integration remain out of scope. SQLite conversation persistence and brokered tools are separate HLNA-owned slices.

## Focused test coverage

`tests/unit/test_ollama_client.py` uses a local standard-library HTTP test server. It exercises:

- health/version and installed-model parsing
- explicit chat history and request options
- multiple NDJSON events split across HTTP writes
- final completion metadata
- malformed NDJSON handling
- HTTP service errors
- early client stream closure
- rejection of non-loopback endpoints and unsupported message roles

These tests do not require Ollama, model weights, internet access or third-party Python packages. They are not a live generation or performance test.

## Windows validation

Run from the repository root:

```powershell
$env:PYTHONPATH = "src"
py -3.13 -m unittest discover -s tests/unit -v
git status --short --branch
```

The existing capability-broker tests should continue to pass alongside the provider tests. Report the complete output. No dependency installation is required.

## Live proof still required

Before calling the provider operational, check whether Ollama is already installed and running, then test version, model listing, one harmless chat, timeout behavior and early stream closure against that local service. Do not download a model automatically. Measure cancellation behavior rather than assuming that closing the client response terminates server generation.
