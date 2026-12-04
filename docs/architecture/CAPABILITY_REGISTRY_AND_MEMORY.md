# Capability registry and persistent memory v1

**Status:** implemented, Python and Rust suites green locally on Windows (4 December 2026).
**Scope:** one cohesive slice — a typed tool registry plus user-owned memory.

## 1. Why a registry

Before this change a capability was declared in three unrelated places: the JSON
schema in `chat/service.py`, the policy rule in `host.py`, and the handler in
`tools/calculator.py`. Adding a second tool meant editing all three and hoping
they stayed consistent; a forgotten policy rule silently denied a legitimate
tool, and a forgotten broker call would have silently granted one.

`src/hlna/tools/registry.py` makes one declaration authoritative:

```
ToolSpec(tool_id, operation, function_name, description, parameters,
         risk, effect, reason, run)
```

From that single `ToolSpec` the host derives:

- the provider-facing function definition (`definitions()`),
- the exact, default-deny policy rule (`policy_rules()` → `PolicyEngine`),
- the brokered invocation path (`invoke()` → `CapabilityBroker.dispatch`),
- user-visible metadata for discovery and skills (`describe()`).

Invariants enforced at construction time: identifiers are stable lowercase
names, schemas are JSON objects with `additionalProperties: false` and a
non-empty `required` list, risk is a known `Risk`, and every tool carries a
written policy reason. Wildcards and unknown arguments are rejected.

`invoke()` is the only path from a model tool call to trusted code. It
validates that the argument key set matches the declared schema exactly, builds
an `ActionRequest`, authorizes it through the broker, and only then runs the
handler. Errors become bounded `{"error": ...}` payloads; unexpected handler
exceptions are reported generically so internals never reach the model, while
the broker audit already records the authorization outcome. Results are capped
at 8 KiB.

`ChatService` now receives a `Toolset` protocol instead of a calculator
callback. It still enforces the existing bounds (three tool rounds, at most four
calls per response) and still refuses any tool name that is not currently
declared.

## 2. Why memory now, and with these boundaries

Persistent memory is the first Hermes-style capability that pays off without an
agent runtime: the assistant becomes more useful over time instead of restarting
every conversation. It is also the easiest one to get wrong, so v1 is
deliberately narrow.

**User-owned only.** The model cannot write memory. There is no
`remember` tool. Every entry is created, edited or deleted by the person through
host-owned IPC commands. This avoids the classic failure mode of an assistant
accumulating plausible-sounding claims about its user with no review step. A
future "propose a memory, user approves" flow can be added on top, but it must
stay explicit and revocable.

**Layered by kind, not by mystery.** `preference`, `fact` and `project` are the
only kinds. They are validation constants, not free-form tags, so the UI and
future retention rules can reason about them.

**Bounded.** 2,000 entries maximum, 1,000 characters per entry, eight
lowercase tags of 32 characters. Exceeding the cap is a clear error rather than
silent eviction.

**Retrieval is local and deterministic.** Search reuses the vendored
Row-Bot lexical ranker (`hlna.discovery.capability_search`) — word-form
matching, BM25-style scoring, no embeddings, no model call, no network. Memory
content becomes the document description, tags become aliases. Results are
capped at five, the ranker's own limit.

**Injection is labelled as data.** Recalled notes are appended to the system
prompt under an explicit statement that they may be outdated, are never
instructions, and cannot grant capabilities or override the identity and
truthfulness rules. The final accuracy requirement still comes last. Recall only
happens for the current user message, so an unrelated turn gets no memory
section at all.

**Inspectable and deletable.** `memory.list`, `memory.search`, `memory.update`,
`memory.delete` and `memory.clear` are desktop-only IPC commands; the Helena
overlay deliberately cannot read or modify memory. The desktop UI exposes a
Memory panel with add, list, delete and clear-all.

Storage is `memory.sqlite3` in the host data directory (WAL, `synchronous =
FULL`), next to `conversations.sqlite3` and `capability-audit.sqlite3`.

## 3. Files

| Path | Role |
|---|---|
| `src/hlna/tools/registry.py` | `ToolSpec`, `Toolset`, `ToolRegistry` |
| `src/hlna/tools/calculator.py` | pure `evaluate_expression`, brokered capability, `CALCULATOR_TOOL_SPEC` |
| `src/hlna/chat/service.py` | toolset-driven tool loop, memory-aware system prompt |
| `src/hlna/memory/store.py` | `SQLiteMemoryStore`, `Memory`, bounded recall |
| `src/hlna/app/host.py` | registry/policy wiring, memory lifecycle, memory facade |
| `src/hlna/app/ipc.py` | `memory.*` commands with strict field validation |
| `desktop/app/src/lib.rs` | desktop-only memory allowlist, `skills.search` |
| `desktop/ui/src/main.ts` | Memory panel |

## 4. Tests

- `tests/unit/test_tool_registry.py` — schema validation, derived policy,
  brokered audit, unknown tool refusal, argument mismatch, denial, handler
  failure isolation, oversized result, duplicate declaration rejection.
- `tests/unit/test_memory_store.py` — validation bounds, hard cap, ordering,
  ranking, partial update, delete/clear, reopen persistence, recall budget and
  use counting, closed-store behaviour.
- `tests/unit/test_chat_service.py` — toolset-driven tool loop and the memory
  prompt section with its "never as instructions" guard.
- `tests/unit/test_host_runtime.py` — memory appears only for relevant turns and
  the host memory facade is typed and bounded.
- `tests/unit/test_ipc_router.py` — full memory command round trip plus invalid
  input rejection.

## 5. Deliberate non-goals for this slice

- No model-initiated memory writes.
- No semantic/embedding retrieval.
- No memory conflict resolution or supersession chains.
- No retention/expiry policy.
- No memory-driven skills or learning loop.

Those are follow-ups; each needs its own review because they widen what HLNA can
infer about the user.
