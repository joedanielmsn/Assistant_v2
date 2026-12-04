# Activity journal and permissions surface

**Status:** implemented (4 December 2026). Local Windows evidence: 157 Python unit
tests, Rust host-policy suite (5 tests) and process bridge (10 tests), Vite UI
build. CI green on the preceding commit `0c70828`; this batch has not been
through GitHub Actions yet.

## Why this before autonomy

Missions and background work are the next product step, but they are only
acceptable if the user can see what the assistant did and what it is allowed to
do. Both surfaces are read-only in this slice, which keeps them honest: no
policy editing, no approval minting, no bypass of the broker.

## Activity journal

`activity.list` returns the newest capability decisions from the existing
append-only `capability_events` table:

| Field | Notes |
|---|---|
| `occurred_at` | Unix seconds (float); the UI renders local time |
| `tool_id`, `operation` | The exact policy action that was evaluated |
| `risk` | `read`/`write`/`network`/`execute`/`sensitive` |
| `effect` | `allow`, `log`, `ask`, `block` |
| `reason` | Host-authored explanation, never model text |
| `mission_id`, `approved_by` | Present for later autonomy/approval work |

Deliberately not exposed: the request fingerprint, request ID, raw arguments and
any secret. The sink never stored arguments in the first place, and the IPC layer
projects only the fields above, so a future schema addition cannot leak by
accident. `SQLiteAuditSink.recent(limit)` is bounded to 1–200 rows and ordered by
the monotonic `sequence` column, not by timestamp.

The journal is append-only at the storage layer: existing triggers reject
`UPDATE` and `DELETE` on `capability_events`, so the activity surface cannot be
used to rewrite history.

## Permissions view

`permissions.list` returns `ToolRegistry.describe()` — the same declarations the
broker enforces:

`tool_id`, `operation`, `function_name`, `description`, `risk`, `effect`,
`arguments` (required argument names), `reason`.

Handlers are never included, so the view cannot be used to invoke anything. What
it shows is what actually runs: because the registry derives the `PolicyRule`
from the same `ToolSpec`, the displayed effect cannot drift from the enforced
effect. A tool without a rule is blocked, which is why the protected paths still
show `block` in the journal rather than disappearing.

## What this is not

- Not a settings editor. Policy changes still require code and a review.
- Not an approval UI. `CapabilityBroker.approve()` is intentionally not exposed;
  no current tool needs interactive approval.
- Not an audit export. Export and retention policy are open questions with legal
  and privacy implications.

## Surface behaviour

Both panels live in HLNA Desktop only. The Helena overlay is denied
`activity.list` and `permissions.list` in the Rust window allowlist, so an
always-on-top companion cannot enumerate the machine's capability surface.

The Permissions panel also states the local-only reality: conversations, memory
and the audit live in the host data directory, and no cloud provider exists yet.

## Tests

- `tests/unit/test_ipc_router.py::test_permissions_and_activity_are_read_only_host_views`
  asserts the capability list contents, the absence of handlers, the recorded
  calculator decision and its projected fields, and rejection of out-of-range
  limits.
- `tests/unit/test_system_info.py::test_recent_activity_is_newest_first_and_bounded`
  asserts newest-first ordering across two different tools and the 1–200 bound.
- `desktop/app/src/lib.rs` policy tests assert the desktop allowlist includes the
  two new commands and the overlay does not.
