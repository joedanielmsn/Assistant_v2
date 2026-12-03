# Ollama provider proof-of-fit review — 3 December 2026

**Pinned upstream:** `siddsachar/row-bot@29f38e47f76e41ba86e866b5d91454f4fd4899c1`  
**Status:** source review complete; clean-environment import probe and runtime proof remain outstanding.

## Findings

The static AST report identified six modules in the unconditional module-level closure of `row_bot.providers.ollama`:

- `row_bot.providers.ollama`
- `row_bot.providers.catalog`
- `row_bot.providers.capabilities`
- `row_bot.providers.models`
- `row_bot.providers.minimax`
- `row_bot.providers.presets`

The pinned source was then inspected directly. The Ollama module mainly provides model-family classification, capability inference, metadata conversion and an optional tool round-trip probe. It is not a standalone chat transport. It imports provider catalog and model abstractions, which in turn connect it to a general multi-provider catalogue.

The optional `probe_ollama_tool_round_trip()` function lazily imports `httpx` and `row_bot.models`. It is not needed to send an ordinary chat request. The large `row_bot.models` module must not become a hidden dependency of the normal chat path.

The six-module closure has no third-party module-level imports according to the static report. This is a promising result, but AST analysis does not prove that the modules import successfully in a clean environment, nor does it resolve every dynamic or conditional dependency. A disposable import probe is still required before any reuse decision.

## Dependency decision

The pinned Row-Bot root project declares a broad base dependency profile including FastAPI/Starlette/Uvicorn, multiple LangChain integrations and provider SDKs, LangGraph, search clients, NumPy, scheduling, desktop integrations and other unrelated capabilities. HLNA will not inherit that base profile and will not install the Row-Bot package merely to obtain Ollama support.

The pinned lockfile records `httpx 0.28.1` and its transitive dependencies (`anyio`, `certifi`, `httpcore`, `idna`). This corroborates upstream use of HTTPX, but does not by itself establish that HLNA must use it.

**Chosen direction:** implement an HLNA-owned, narrow REST adapter. Evaluate a small async HTTP client for streaming and cancellation; keep all Python dependencies inside a project-local environment. Pin exact versions and complete the licence inventory before adding the dependency to the normal install profile.

## Initial provider scope

Include only:
1. Local service health/version check.
2. Installed-model listing.
3. Chat request with explicit conversation messages.
4. Incremental text streaming and final usage/timing metadata where available.
5. Explicit client-side cancellation and clear timeout/error reporting.

Defer model downloads, tool calling, cloud offload, images, embeddings, provider catalog aggregation and model-family capability heuristics. These can be added behind separately tested interfaces later.

The official Ollama API documents `POST /api/chat`, message history, stream control and final response metadata. Streaming is newline-delimited JSON:
- Chat API: https://docs.ollama.com/api/chat
- Streaming: https://docs.ollama.com/api/streaming

The API material reviewed does not establish a hard guarantee that closing the client connection always stops server-side generation. HLNA must not promise that until it is tested against a local service. The adapter must at minimum promptly close its response stream and release its own reader/task.

## Proof-of-fit gates

- [ ] Disposable Python 3.13 import probe of the six-module upstream closure.
- [ ] Separate probe of the optional upstream tool-capability function.
- [ ] HLNA-owned adapter tests using a mocked local HTTP API (no Ollama installation required).
- [ ] Tests for chunk boundaries, malformed NDJSON, service errors, timeouts, stream closure and cancellation.
- [ ] Exact minimal dependency lock and licence review.
- [ ] Live local Ollama test before any claim of working generation/cancellation.

## Reuse and privacy boundaries

No upstream provider source has been copied into `src/hlna`. Do not adopt the broad provider catalog or model module simply to reuse Ollama metadata helpers. Keep the default base URL loopback-only (`127.0.0.1`); changing to a remote host must be an explicit user configuration and clearly treated as a network/privacy boundary. Do not add telemetry, automatic model pulls or cloud routing.

## Current state

- Capability broker: 11/11 unit tests pass on the user's Windows Python 3.13 installation.
- Repository branches `main` and `integration/row-bot-v5.4.0` were synchronized at `4e28c7f629936578d18e5069dd2f886f4e3d1446` before this research note.
- No upstream source copied, no dependencies installed, no Ollama service/model assumed, and no live provider runtime tested.
