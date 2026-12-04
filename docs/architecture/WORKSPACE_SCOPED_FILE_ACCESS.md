# Workspace-scoped file access

**Status:** implemented (4 December 2026). Local Windows evidence: 172 Python unit
tests, Rust host-policy suite (5), Rust process bridge (10), Vite UI build. This
batch has not been through GitHub Actions yet.

## The permission model is the grant

HLNA has no ambient filesystem access. The user adds a folder in the Workspace
panel; that grant is the entire scope. Without a grant there is nothing to
address, and the tools fail with "unknown workspace folder" before any file is
touched.

A grant records `id`, `label`, resolved absolute `path` and `created_at` in
`workspace-roots.json` under the host data directory. The file is replaced
atomically and parsed strictly: unknown schema versions, unknown fields, duplicate
IDs, oversized documents and non-object roots are rejected rather than reset, so
a corrupt prefs file cannot silently widen or erase access.

Rejected at grant time: relative paths, paths that do not exist or are not
folders, filesystem roots (granting `C:\` or `/` is refused), UNC/network paths,
duplicates (case-insensitive on Windows) and more than eight folders.

## Path containment

`WorkspaceGrants.resolve()` is the only way a model-supplied path becomes a real
path:

1. Control characters, overlong values, leading `/` or `\` and drive-qualified
   paths are refused outright.
2. The remainder is joined to the granted root and **resolved** (symlinks,
   junctions and `..` segments collapse).
3. The resolved path must still be inside the granted root, compared
   case-insensitively on Windows.

Because the check happens after resolution, a symlink inside the folder that
points elsewhere is refused for the same reason a `..` traversal is. Error
messages say only "path escapes the granted folder" — they never echo the
absolute path back to the model.

## What the tools can and cannot do

| Function | Operation | Behaviour |
|---|---|---|
| `workspace_files_list` | `workspace_files.list` | One folder: name, kind, size. At most 200 sorted entries plus a `truncated` flag. |
| `workspace_files_read` | `workspace_files.read` | One UTF-8 text file, at most 64 KiB, with a binary probe. |

Both return **relative** paths only (`notes.txt`, `sub/inner.txt`, `.` for the
root), so absolute machine paths never enter model context or logs. There is no
write, delete, rename, copy, move or execute capability anywhere in this slice,
and no shell, subprocess or PowerShell is used to read a file.

Extra refusals in `read`: files whose name looks like a credential (`.env`,
`id_rsa`, `credentials.json`, `*.pem`, `*.key`, `*.pfx`, `*.p12`, `.npmrc`,
`.pypirc`, `.netrc`) and anything larger than the read limit are rejected rather
than truncated, because a silently cut secret or a half-read source file is worse
than a clear error.

## Policy, audit and surfaces

Each function is a `ToolSpec` with `Risk.READ`, `Effect.ALLOW` and its own exact
rule. Both are registered in the same `ToolRegistry` as the calculator, so every
call is brokered and appears in the activity journal as
`workspace_files.list` / `workspace_files.read`. Removing the rule blocks the
tool and records a `block` event.

`workspace.list`, `workspace.add` and `workspace.remove` are desktop-only IPC
commands. The Helena overlay is denied all three, so an always-on-top companion
cannot grant itself file access. The Workspace panel shows each grant's absolute
path to the person who created it (their own data), and offers revoke.

## Why not a folder picker

A native folder dialog would add the Tauri dialog plugin, a new Rust dependency
and a permission surface for a feature that a pasted path already covers. The
panel is explicit about what it accepts, and validation happens in the host, not
the UI. A picker can be added later without changing the grant model.

## Tests

- `tests/unit/test_workspace_grants.py` — add/list/persist, duplicates, relative
  and missing paths, filesystem-root and UNC refusal, the eight-folder cap,
  containment against `..`, absolute and drive-qualified paths, removal, and
  corrupt-state rejection.
- `tests/unit/test_workspace_tools.py` — listing, subfolder listing, relative
  output, text read, binary/oversized/credential refusal, escape refusal without
  echoing paths, unknown grant, wrong arguments, and audit coverage for allowed
  calls.
- `tests/unit/test_ipc_router.py` — the full `workspace.*` round trip plus invalid
  input rejection.
- `desktop/app/src/lib.rs` policy tests — desktop allowlist includes the three
  commands; the overlay does not.
