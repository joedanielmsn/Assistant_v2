# HLNA Ollama adapter — first transport slice

**Status:** implemented in HLNA-owned source; basic Windows chat and persistence confirmed; one live host-level tool call verified; installed-UI integration remains to be verified.
**Date:** 3 December 2026

## Scope

The adapter under `src/hlna/providers/ollama.py` uses only Python's standard library. It deliberately exposes three operations:

- `version()` — GET `/api/version`
- `list_models()` — GET `/api/tags`
- `chat_stream(model, messages, ...)` — POST `/api/chat` with explicit conversation history and streaming enabled
- Optional model tool schemas and structured tool-call parsing for the trusted host orchestration loop

It defines small typed message, tool-call, model, version and stream-event records, and separates transport, service and protocol errors. Supported chat roles include system, user, assistant and tool. No upstream Row-Bot code is imported or copied.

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

Model downloads, arbitrary tool execution, images, embeddings, cloud providers and model catalog heuristics remain out of scope. The only model-callable capability is the host-registered bounded calculator; every invocation still passes through the capability broker. SQLite conversation persistence and UI integration remain separate HLNA-owned slices.

## Focused test coverage

`tests/unit/test_ollama_client.py` uses a local standard-library HTTP test server. It exercises:

- health/version and installed-model parsing
- explicit chat history and request options
- tool schema serialization, structured tool-call parsing and tool-result message round trips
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

The capability-broker tests verify that model-requested calculator work remains policy-controlled. Report the complete output. No dependency installation is required.

## Live proof still required

Before calling tool use operational, verify a harmless calculator request through the installed UI and inspect the local audit event. Also measure cancellation behavior rather than assuming that closing the client response terminates server generation. Do not download a model automatically.
