# Row-Bot Static Import Graph Findings — 3 December 2026

**Pinned source:** `siddsachar/row-bot@29f38e47f76e41ba86e866b5d91454f4fd4899c1`  
**Evidence:** user-run AST import graph, uploaded 3 December 2026  
**Status:** preliminary static analysis; no upstream application imports or runtime probes were executed.

## 1. Executive result

The local run completed successfully: **865 Python modules indexed, 30,521 import edges, zero parse errors**.

The first report presented all-scope transitive closures. Those closures include imports nested inside functions, async functions, classes, and conditional/try blocks. They are conservative potential-dependency upper bounds, not ordinary module-import footprints. A second calculation over the same JSON, restricted to unconditional module-level imports (`scope == "module"` and `conditional == false`), gives a much more useful first approximation of eager import boundaries.

| Requested root | All-scope potential closure | Unconditional module-level closure |
|---|---:|---:|
| `row_bot.app` | 790 | 81 |
| `row_bot.providers.ollama` | 674 | 6 |
| `row_bot.models` | 674 | 7 |
| `row_bot.threads` | 674 | 6 |
| `row_bot.agent` | 674 | 38 |
| `row_bot.tools` | 674 | 9 |
| `row_bot.knowledge_graph` | 674 | 4 |
| `row_bot.mcp_client.runtime` | 674 | 14 |
| `row_bot.voice.coordinator` | 1 | 1 |

**Interpretation correction:** the 674-module figure does not mean that importing each of these roots eagerly imports 674 modules. Function-local imports and conditional imports inflate that number substantially. The unconditional module-level closures are small for several candidates. They still require source review and clean-environment import probes before reuse.

## 2. Candidate boundaries

### Ollama provider

The unconditional module-level closure is six internal modules:

- `row_bot.providers.ollama`
- `row_bot.providers.catalog`
- `row_bot.providers.capabilities`
- `row_bot.providers.models`
- `row_bot.providers.minimax`
- `row_bot.providers.presets`

The provider module's module-level imports are standard-library imports plus the two internal provider modules it imports directly. The source also has deferred imports: `probe_ollama_tool_round_trip()` imports `httpx` and `row_bot.models` inside the function; `ollama_model_info()` conditionally imports provider reasoning support. The all-scope closure expands through `row_bot.models`, `data_paths`, tools, registry, and broader agent infrastructure.

**Disposition:** the Ollama provider is now a plausible proof-of-fit candidate, not automatically rejected as coupled. Probe the six-module eager boundary in a clean Python 3.13 environment, then separately test the optional tool-probe path and its `httpx` dependency. Do not import the full all-scope closure as a baseline.

### Models

The unconditional module-level closure is seven internal modules. Its external module-level imports are standard-library modules. The source has a conditional optional `ollama` import and deferred provider-selection/model-resolution imports. This is a candidate for a narrowly scoped model/provider contract review, not a reason to reuse the entire `models.py` module without extraction.

### Threads

The unconditional module-level closure is six internal modules, but it directly imports `langgraph.checkpoint.sqlite.SqliteSaver`. The source also reaches tasks, memory extraction, autonomy and other application functionality through deferred imports.

**Disposition:** not a lightweight baseline persistence layer. Prefer HLNA-owned SQLite conversation/event persistence; consider upstream thread logic only if a specific capability justifies LangGraph and its dependency/licence cost.

### Agent

The unconditional module-level closure is 38 internal modules and includes `langchain_core` and `langgraph` imports. Its potential closure is broad.

**Disposition:** reference selected orchestration patterns; do not import the upstream agent module into the baseline.

### Tools

The unconditional module-level closure is nine internal modules, including the tool registry. The registry's function-local imports reach integrations and agent code. This means the module-level footprint is smaller than the all-scope closure, but the registry remains an undesirable default integration point for HLNA's least-privilege design.

**Disposition:** implement an HLNA-owned small tool registry and permission broker. Reuse individual tool logic only after independent review.

### Knowledge graph

The unconditional module-level closure is four internal modules and has module-level third-party imports `networkx` and `numpy`.

**Disposition:** keep graph memory optional; first evaluate a simpler SQLite-backed memory design and measure whether graph-specific retrieval provides enough value to justify its footprint.

### MCP runtime

The unconditional module-level closure is 14 internal modules and has module-level `langchain_core` and `pydantic` imports. The all-scope closure reaches a much larger plugin/integration/application surface.

**Disposition:** retain MCP as a later optional capability behind HLNA's permission broker. Do not adopt this runtime as the initial integration boundary.

### Voice coordinator

The unconditional and all-scope closures are both one module. Its imports are from the Python standard library (`collections`, `dataclasses`, `threading`, `time`, `typing`, and `__future__`). The coordinator contains session state, callback identity checks, event handling and realtime state tracking.

**Disposition:** strongest isolated source-reuse candidate from this graph. Still verify the exact upstream licence/notice, inspect the complete module for assumptions and test it independently before adapting it. Its isolation does not mean the complete voice stack is dependency-free; speech engines/transports remain separate optional systems.

## 3. Dependency mapping limitation

The first uploaded report listed 196 external top-level import names, but every installed-distribution mapping was empty. This is consistent with running the script using the user's general Python 3.13 interpreter rather than a Row-Bot dependency environment. Standard-library imports also naturally have no package-distribution mapping.

Therefore the first report's global external-import list is not a per-root dependency inventory and does not establish that all third-party packages are missing or unused. The analyzer has been updated to:

- report unconditional module-level closures separately from all-scope potential closures;
- report external imports per root;
- separate standard-library/builtin names from third-party imports;
- distinguish deferred/conditional imports from eager module-level imports;
- label distribution mappings as dependent on the interpreter used to run the audit.

The revised report must be regenerated locally before dependency conclusions are finalized.

## 4. Next verification sequence

1. Rerun the revised analyzer with Python 3.13 and provide the regenerated Markdown/JSON reports.
2. Compare each candidate's module-level and deferred third-party imports with the pinned Row-Bot `uv.lock` and the existing licence audit.
3. Build a disposable, minimal Python 3.13 environment for the six-module Ollama boundary. Install only dependencies justified by the pinned lock and run import probes with no network calls or model downloads.
4. Probe the deferred Ollama tool-capability check separately; it must not be required for ordinary local chat.
5. Inspect and test `row_bot.voice.coordinator` independently as a possible small adapted component.
6. Keep the full Row-Bot source audit-only until proof-of-fit, privacy, licence and payload gates pass.

## 5. Method limitations

- This is AST analysis, not runtime import tracing. It does not execute code, resolve dynamic imports, or prove which branches execute.
- The module-level closure is a useful eager-import approximation, not a complete runtime guarantee.
- Imports under `if`, `try`, function, async-function and class scopes are recorded but require manual interpretation.
- A `from package import member` edge may refer to an attribute rather than an independently importable module.
- Root-specific third-party import lists remain static candidates; compare them with the pinned lockfile and clean environment.
- This document is not a licence opinion or permission to redistribute upstream source.
