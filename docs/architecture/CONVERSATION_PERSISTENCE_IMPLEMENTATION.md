# HLNA conversation persistence — initial implementation

**Status:** Implemented; Windows unit validation pending.  
**Scope:** HLNA-owned local SQLite history. No Row-Bot persistence code is imported.

## Design

- Uses Python's standard-library `sqlite3`; no new runtime dependency.
- Stores conversation ID, optional title, creation/activity timestamps, message ID, conversation ID, role, plain-text content and monotonic insertion sequence.
- Supports creating conversations, retrieving metadata, listing recent conversations, appending messages and chronological pagination.
- User, assistant and system roles only. Tool messages are intentionally excluded until a separate tool-result contract is designed.
- Message insert and conversation activity update share one `BEGIN IMMEDIATE` transaction.
- SQLite foreign keys, WAL mode and FULL synchronous mode are enabled.
- Parameterized SQL is used throughout.
- One connection is protected by a re-entrant lock for safe use by multiple host threads in this process.
- Reopening the database preserves history.

## Privacy and security boundaries

- No telemetry, cloud sync, provider credentials, attachments, raw tool arguments or filesystem targets are stored.
- Message text is persisted as supplied. The UI must clearly communicate local storage and provide a future user-controlled deletion/export policy before release.
- The SQLite file is not encrypted by this module. Use OS-backed data protection and appropriate file permissions in the desktop host before storing sensitive user conversations.
- SQLite triggers are not presented as tamper-proof security. A process with filesystem access can alter the database.
- This store is not a substitute for capability authorization and does not execute tools.

## Deliberate omissions

- No automatic title generation, FTS/search, embeddings, summaries, retention cleanup or cross-device sync.
- No edit/delete API yet; add these only with explicit UX and recovery semantics.
- No provider or UI integration in this slice.
- No claim of crash-proofing beyond SQLite transaction guarantees and configured synchronous mode.

## Validation

Run the focused and complete unit suite on Windows:

```powershell
Set-Location "$HOME\\Projects\\Assistant_v2"
$env:PYTHONPATH = "src"
py -3.13 -m unittest discover -s tests/unit -v
git status --short --branch
```
