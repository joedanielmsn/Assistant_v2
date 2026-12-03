# Persistent host configuration and IPC command boundary

**Status:** Implemented; CI validation pending.  
**Contract version:** 1  
**Dependencies:** Python standard library only.

## Host configuration

`HostConfigStore` stores only non-secret host preferences in a small JSON document. The data directory is supplied by trusted host startup code and is never read from the settings file. API keys, tokens, arbitrary extension keys and remote Ollama URLs are rejected.

The store:
- Writes through a same-directory temporary file, flushes it, then atomically replaces the destination
- Enforces a 64 KiB file limit, strict UTF-8/JSON, duplicate-key rejection and finite numeric values
- Uses explicit schema version 1
- Migrates the initial unversioned/schema-0 settings shape by adding current defaults, validates it, then atomically writes version 1
- Rejects unknown fields and future schema versions rather than guessing
- Preserves host-controlled data paths across settings loads

`HostRuntime.from_settings(data_dir, settings_path, ...)` is the composition-root entry point for loading preferences before constructing runtime resources. The settings file is not a secret store and inherits the user's filesystem/OS access controls; encryption and platform-specific ACL hardening are not claimed.

## IPC envelope

`IpcCommandRouter.dispatch_json` accepts a UTF-8 JSON request with exactly four envelope fields:

- `contract_version`: integer, currently 1
- `request_id`: caller-provided non-empty string (maximum 128 characters)
- `command`: allowlisted command name
- `payload`: command-specific object

Responses carry the contract version, request ID, success flag and result or structured error. Duplicate JSON keys, unknown envelope/payload fields, unsupported versions, non-finite numbers and requests over 1 MiB are rejected. User text and model names have independent byte limits. The router retains at most 64 stream handles and protects its registry against concurrent command dispatch; callers should consume terminal events to release entries.

## Allowlisted commands

- `host.health`
- `models.list`
- `conversations.create`, `conversations.list`, `conversations.messages`
- `chat.start`, `chat.cancel`, `chat.next_event`
- `calculator.evaluate`

Chat starts return a stream ID. The caller polls `chat.next_event` with a bounded wait (0–25 seconds); events retain the versioned `AppEvent` contract. This is a simple transport-neutral bridge suitable for a first desktop shell, not a final push-based IPC implementation.

Unknown commands are denied. There is no shell, arbitrary method invocation, filesystem access, plugin, MCP, approval or model-selected tool-dispatch command.

## Security boundary and limitations

This router is an allowlist and validation layer, **not caller authentication or an OS security boundary**. It must remain inside a trusted host process until a concrete transport is selected and authenticated. Do not expose a raw unauthenticated TCP listener or bind it to a network interface. The eventual desktop IPC transport must validate the peer/process, restrict origins, enforce message limits and keep privileged host objects private.

The host's capability broker remains responsible for tool authorization. IPC does not bypass it; the only exposed tool operation is the bounded calculator already routed through the broker. The current router does not add new capabilities.

## Validation

Tests use temporary files, temporary SQLite databases and mocked provider streams. They require no Ollama server or model download. GitHub Actions runs the full unit suite on Windows and Linux with Python 3.13.
