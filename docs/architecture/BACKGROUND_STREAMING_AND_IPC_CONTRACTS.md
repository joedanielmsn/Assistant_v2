# Background chat streaming and application contracts

**Status:** Implemented; Windows validation pending.  
**Contract version:** 1  
**Dependencies:** Python standard library only.

## Background execution

`HostRuntime.start_chat(ChatStartRequest)` starts a blocking Ollama/chat-service iterator on a dedicated daemon worker thread. The UI receives a `ChatStreamHandle`, never a provider iterator. The handle exposes a thread-safe `get(timeout)`, iteration, and cooperative `cancel()`.

Each active stream has a bounded event buffer. Producers apply backpressure when the consumer is slow; memory use is bounded by configured queue capacity and maximum concurrent streams. The host defaults to two concurrent streams and 64 queued events per stream. Both settings have conservative validated limits.

The event sequence contains zero or more `delta` events followed by exactly one terminal event: `completed`, `cancelled`, or `error`. Terminal state is held separately from the bounded delta buffer, so a full buffer cannot prevent worker completion. After terminal delivery, reading raises `StopIteration`.

## Cancellation and shutdown

Cancellation is cooperative. It is checked between provider events and while waiting for buffer capacity. The worker closes the chat-service iterator in its own thread; the host does not attempt to close a generator concurrently with its active execution.

A synchronous socket read already in progress may remain blocked until data arrives or the configured provider timeout expires. `HostRuntime.close()` cancels streams and waits up to `shutdown_timeout`. It returns `True` if all workers stopped. If it returns `False`, SQLite resources remain open until the final worker exits, then are closed automatically. This prevents closing a database underneath an active chat worker.

## UI/IPC contracts

- `ChatStartRequest`: versioned input containing conversation ID, user content, model, optional system prompt, JSON options and keep-alive setting.
- `ChatCancelRequest`: versioned cancellation input containing stream ID.
- `AppEvent`: versioned output containing event ID, stream ID, conversation ID, event kind, text delta, JSON metadata and optional error fields.

Each contract provides `to_dict()` for JSON serialization. Options and metadata are recursively snapshotted at the boundary. These are host-level contracts, not yet a transport protocol or a security boundary; the future desktop IPC layer must still validate the caller, enforce permissions and avoid exposing privileged host objects.

## Limits

This is bounded thread-per-stream execution, not a general task scheduler. There is no persistent job queue, automatic retry, provider-side cancellation guarantee, or cross-process stream recovery. The worker threads are daemon threads so a blocked provider cannot prevent process exit; shutdown still attempts cooperative cleanup. No shell, filesystem, plugin or MCP capability is added.

## Validation

The new tests use mocked provider streams and synchronization events. They do not require Ollama or model downloads. Full Windows command:

```powershell
Set-Location "$HOME\\Projects\\Assistant_v2"
git pull --ff-only origin integration/row-bot-v5.4.0
$env:PYTHONPATH = "src"
py -3.13 -m unittest discover -s tests/unit -v
git status --short --branch
```
