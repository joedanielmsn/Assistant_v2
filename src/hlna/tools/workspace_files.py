"""Read-only file capabilities bound to user-granted workspace folders.

Both tools refuse to operate without an explicit grant, never return absolute
paths, and cannot write, rename, delete or execute anything. Credential-like
filenames are refused even inside a granted folder, and binary or oversized
files are rejected rather than truncated silently.
"""

from __future__ import annotations

from collections.abc import Mapping
from pathlib import Path
from typing import Any

from hlna.security import Effect, Risk
from hlna.tools.registry import ToolSpec
from hlna.workspace import WorkspaceGrants

MAX_LIST_ENTRIES = 200
MAX_READ_BYTES = 64 * 1024
_BINARY_PROBE_BYTES = 4096
_SECRET_NAMES = frozenset(
    {
        ".env",
        ".netrc",
        ".npmrc",
        ".pypirc",
        "credentials",
        "credentials.json",
        "id_dsa",
        "id_ecdsa",
        "id_ed25519",
        "id_rsa",
    }
)
_SECRET_SUFFIXES = (".pfx", ".p12", ".pem", ".key", ".keystore")


def _entry_payload(path: Path) -> dict[str, Any]:
    try:
        is_dir = path.is_dir()
        size = None if is_dir else path.stat().st_size
    except OSError:
        is_dir, size = False, None
    return {"name": path.name, "kind": "folder" if is_dir else "file", "size": size}


def _relative(target: Path, root_path: str) -> str:
    base = Path(root_path)
    try:
        return target.relative_to(base).as_posix() or "."
    except ValueError:
        return target.name


def list_folder(grants: WorkspaceGrants, arguments: Mapping[str, Any]) -> dict[str, Any]:
    root_id = _text_argument(arguments, "root_id")
    relative = arguments.get("path", "")
    if not isinstance(relative, str):
        raise ValueError("path must be a string; use an empty string for the folder root")
    root = grants.get(root_id)
    target = grants.resolve(root_id, relative)
    if not target.exists():
        raise ValueError("that path does not exist in the granted folder")
    if not target.is_dir():
        raise ValueError("that path is a file, not a folder")
    try:
        children = sorted(target.iterdir(), key=lambda item: item.name.casefold())
    except OSError as exc:
        raise ValueError("the folder could not be read") from exc
    entries = [_entry_payload(child) for child in children[:MAX_LIST_ENTRIES]]
    return {
        "folder": _relative(target, root.path),
        "entries": entries,
        "truncated": len(children) > len(entries),
    }


def read_file(grants: WorkspaceGrants, arguments: Mapping[str, Any]) -> dict[str, Any]:
    root_id = _text_argument(arguments, "root_id")
    relative = _text_argument(arguments, "path")
    root = grants.get(root_id)
    target = grants.resolve(root_id, relative)
    if target.name.casefold() in _SECRET_NAMES or target.name.casefold().endswith(_SECRET_SUFFIXES):
        raise PermissionError("refusing to read a credential-like file")
    if not target.exists():
        raise ValueError("that file does not exist in the granted folder")
    if not target.is_file():
        raise ValueError("that path is a folder, not a file")
    try:
        size = target.stat().st_size
    except OSError as exc:
        raise ValueError("the file could not be read") from exc
    if size > MAX_READ_BYTES:
        raise ValueError(f"file is larger than the {MAX_READ_BYTES} byte read limit")
    try:
        with target.open("rb") as handle:
            payload = handle.read(MAX_READ_BYTES + 1)
    except OSError as exc:
        raise ValueError("the file could not be read") from exc
    if b"\x00" in payload[:_BINARY_PROBE_BYTES]:
        raise ValueError("that file looks binary; only text files can be read")
    try:
        content = payload.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ValueError("that file is not UTF-8 text") from exc
    return {
        "file": _relative(target, root.path),
        "bytes": len(payload),
        "content": content,
    }


def _text_argument(arguments: Mapping[str, Any], name: str) -> str:
    value = arguments.get(name)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{name} must be a non-empty string")
    return value


_LIST_PARAMETERS = {
    "type": "object",
    "properties": {
        "root_id": {
            "type": "string",
            "description": "Identifier of a folder the user granted to HLNA.",
        },
        "path": {
            "type": "string",
            "description": "Relative folder path inside the grant; use an empty string for its root.",
        },
    },
    "required": ["root_id", "path"],
    "additionalProperties": False,
}

_READ_PARAMETERS = {
    "type": "object",
    "properties": {
        "root_id": {
            "type": "string",
            "description": "Identifier of a folder the user granted to HLNA.",
        },
        "path": {
            "type": "string",
            "description": "Relative file path inside the grant.",
        },
    },
    "required": ["root_id", "path"],
    "additionalProperties": False,
}


def workspace_tool_specs(grants: WorkspaceGrants) -> tuple[ToolSpec, ToolSpec]:
    """Declare both read-only file tools against one grant store."""
    return (
        ToolSpec(
            tool_id="workspace_files",
            operation="list",
            function_name="workspace_files_list",
            description=(
                "List one folder inside a folder the user explicitly granted to HLNA. "
                "Returns names, kinds and sizes only, with relative paths. It cannot "
                "see outside the grant and cannot change anything."
            ),
            parameters=_LIST_PARAMETERS,
            risk=Risk.READ,
            effect=Effect.ALLOW,
            reason=(
                "Listing inside a folder the user granted is allowed; paths outside "
                "the grant are refused after resolution."
            ),
            run=lambda arguments: list_folder(grants, arguments),
        ),
        ToolSpec(
            tool_id="workspace_files",
            operation="read",
            function_name="workspace_files_read",
            description=(
                "Read one UTF-8 text file inside a folder the user explicitly granted "
                f"to HLNA. Files over {MAX_READ_BYTES} bytes, binary files and "
                "credential-like files are refused. Read-only; no writing."
            ),
            parameters=_READ_PARAMETERS,
            risk=Risk.READ,
            effect=Effect.ALLOW,
            reason=(
                "Reading a bounded text file inside a granted folder is allowed; "
                "credential-like files and paths outside the grant are refused."
            ),
            run=lambda arguments: read_file(grants, arguments),
        ),
    )
