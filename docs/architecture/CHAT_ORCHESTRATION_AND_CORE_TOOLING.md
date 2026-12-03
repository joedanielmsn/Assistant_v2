# HLNA chat orchestration and first capability

**Status:** Implemented; Windows validation pending.  
**Runtime dependencies:** Python standard library only.  
**Source ownership:** Original HLNA-owned code; no Row-Bot application modules copied.

## Chat orchestration

`hlna.chat.ChatService` composes the existing Ollama-compatible client with the SQLite conversation store.

- Persists the user message before contacting the provider.
- Builds explicit system/user/assistant history from the stored conversation, with a bounded history window.
- Forwards model options and keep-alive configuration without inventing provider defaults.
- Offers only the bounded calculator as a model-callable function and returns its result to Ollama for a final answer.
- Limits a turn to three tool-call rounds and four calls per model response; unknown tool names are returned as errors and never dispatched.
- Yields incremental provider events to the host.
- Persists the assembled assistant reply only after a completion event.
- Closes the provider stream when the iterator finishes, errors or is closed.
- Serializes turns for the same conversation within one service instance using bounded lock striping.

A failed provider start or interrupted stream leaves the user message in history but does not save an incomplete assistant message. The host can display that the turn was interrupted and allow a retry. The synchronous iterator must run on a worker thread; do not consume it on the UI/event-loop thread. Closing the response is a client-side cancellation signal, not proof that Ollama immediately stops server-side generation or that a blocked socket read can always be interrupted.

## First brokered capability: calculator

`hlna.tools.CalculatorCapability` is the only capability exposed to the first model tool loop. It is a pure arithmetic operation. It parses Python expression syntax into an AST and evaluates only numeric constants, unary signs and a small allowlist of arithmetic operators. It never calls `eval`, executes code, accesses files, or performs network I/O.

Bounds:
- 256-character expression limit
- 64 AST-node limit
- absolute numeric value capped at 1e12
- exponent magnitude capped at 12
- unsupported syntax, names, calls and attributes rejected

Each invocation creates a host-owned `ActionRequest` with fixed tool ID, operation and READ risk, then routes execution through `CapabilityBroker.dispatch`. The host must install an exact policy rule for `calculator.evaluate`; no rule means default deny. Model output cannot set the request's risk level or bypass the broker.

This is not a general-purpose Python evaluator and is not an OS sandbox. Shell, arbitrary code, filesystem access, plugins and MCP remain disabled.

The model supplies only a proposed tool name and JSON arguments. The trusted chat service maps the one known name to the calculator adapter; the adapter constructs the `ActionRequest` and the broker applies policy and writes the audit event. Model output cannot choose a handler, policy effect, risk level or approval token. Tool-call/result messages are ephemeral provider context; only the completed user-facing assistant reply is persisted.

## First-party skills

The versioned built-in catalog currently contains an optional Calculation skill. The desktop lists its provenance, version, guidance summary and stable tool IDs; users opt in per turn. Only catalog IDs are accepted, and unknown IDs are rejected before a worker starts or a user message is persisted. Skill instructions are static first-party data, not executable code or arbitrary filesystem prompts. Their tool IDs reuse the host's supported function-name constant; skills add guidance but never add handlers or alter broker policy. The overlay may continue to send chats without selecting a skill.

## Validation

Run the focused tests and the complete suite on Windows:

```powershell
Set-Location "$HOME\\Projects\\Assistant_v2"
$env:PYTHONPATH = "src"
py -3.13 -m unittest discover -s tests/unit -v
git status --short --branch
```
