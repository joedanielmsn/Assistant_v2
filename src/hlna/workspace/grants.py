"""Persisted, user-granted folder scopes for read-only file access.

A grant is the whole permission model for file access in this slice: the user
adds a folder, and the host may read inside that folder and nowhere else. There
is no ambient filesystem access, no writing, no deletion, no rename and no
process execution. Every path the model supplies is resolved and re-checked
against the granting root, so ``..`` segments, absolute paths and symlinked
escapes are refused after resolution rather than by string matching.
"""

from __future__ import annotations

import json
import os
import re
import tempfile
import threading
import uuid
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

CURRENT_SCHEMA_VERSION = 1
MAX_ROOTS = 8
MAX_STATE_BYTES = 64 * 1024
MAX_PATH_CHARS = 512
MAX_LABEL_CHARS = 80

_CONTROL = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")
_DRIVE_RELATIVE = re.compile(r"^[A-Za-z]:")


class WorkspaceGrantError(ValueError):
    """A folder grant is invalid, unsupported or unreadable."""


@dataclass(frozen=True, slots=True)
class WorkspaceRoot:
    id: str
    label: str
    path: str
    created_at: str

    def public_dict(self) -> dict[str, str]:
        return {
            "id": self.id,
            "label": self.label,
            "path": self.path,
            "created_at": self.created_at,
        }


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="microseconds")


def _normalized(path: Path) -> str:
    return os.path.normcase(str(path))


def _within(root: Path, target: Path) -> bool:
    """True when ``target`` is the root or inside it, case-insensitively on Windows."""
    try:
        target.relative_to(root)
        return True
    except ValueError:
        base = _normalized(root)
        candidate = _normalized(target)
        return candidate == base or candidate.startswith(base + os.sep)


class WorkspaceGrants:
    """Thread-safe grant store; the JSON file is replaced atomically."""

    def __init__(self, state_path: str | Path) -> None:
        self._path = Path(state_path).expanduser()
        self._lock = threading.RLock()
        self._roots: dict[str, WorkspaceRoot] = {}
        self._load()

    # -- queries ---------------------------------------------------------
    def list(self) -> tuple[WorkspaceRoot, ...]:
        with self._lock:
            return tuple(
                sorted(self._roots.values(), key=lambda root: (root.label.casefold(), root.id))
            )

    def get(self, root_id: str) -> WorkspaceRoot:
        if not isinstance(root_id, str) or not root_id.strip():
            raise ValueError("root_id must be a non-empty string")
        with self._lock:
            root = self._roots.get(root_id.strip())
        if root is None:
            raise WorkspaceGrantError(f"unknown workspace folder: {root_id}")
        return root

    def resolve(self, root_id: str, relative: str) -> Path:
        """Resolve a model-supplied path inside one granted folder, or refuse it."""
        root = self.get(root_id)
        if not isinstance(relative, str):
            raise TypeError("path must be a string")
        if _CONTROL.search(relative):
            raise ValueError("path must not contain control characters")
        if len(relative) > MAX_PATH_CHARS:
            raise ValueError("path is too long")
        candidate = relative.strip().replace("\\", "/")
        if candidate.startswith("/") or _DRIVE_RELATIVE.match(candidate):
            raise PermissionError("path must be relative to the granted folder")
        base = Path(root.path)
        try:
            target = (base / candidate).resolve()
        except (OSError, RuntimeError) as exc:
            raise ValueError("path could not be resolved") from exc
        if not _within(base, target):
            raise PermissionError("path escapes the granted folder")
        return target

    # -- mutations -------------------------------------------------------
    def add(self, path: str, *, label: str | None = None) -> WorkspaceRoot:
        if not isinstance(path, str) or not path.strip():
            raise ValueError("path must be a non-empty string")
        if len(path) > MAX_PATH_CHARS:
            raise ValueError("path is too long")
        if _CONTROL.search(path):
            raise ValueError("path must not contain control characters")
        if path.strip().startswith(("\\\\", "//")):
            raise WorkspaceGrantError("network paths are not supported")
        raw = Path(path.strip()).expanduser()
        if not raw.is_absolute():
            raise WorkspaceGrantError("path must be absolute")
        try:
            resolved = raw.resolve(strict=True)
        except (OSError, RuntimeError) as exc:
            raise WorkspaceGrantError("path does not exist or cannot be read") from exc
        if not resolved.is_dir():
            raise WorkspaceGrantError("path must be a folder")
        if resolved.parent == resolved:
            raise WorkspaceGrantError("grant a specific folder, not an entire filesystem root")
        cleaned_label = (label or resolved.name or str(resolved)).strip()
        if len(cleaned_label) > MAX_LABEL_CHARS:
            raise ValueError(f"label must be at most {MAX_LABEL_CHARS} characters")
        if _CONTROL.search(cleaned_label):
            raise ValueError("label must not contain control characters")
        identifier = str(uuid.uuid4())
        root = WorkspaceRoot(identifier, cleaned_label, str(resolved), _now())
        with self._lock:
            if len(self._roots) >= MAX_ROOTS:
                raise WorkspaceGrantError(f"at most {MAX_ROOTS} workspace folders are allowed")
            if any(_normalized(Path(item.path)) == _normalized(resolved) for item in self._roots.values()):
                raise WorkspaceGrantError("that folder is already granted")
            self._roots[identifier] = root
            try:
                self._save()
            except Exception:
                self._roots.pop(identifier, None)
                raise
        return root

    def remove(self, root_id: str) -> bool:
        if not isinstance(root_id, str) or not root_id.strip():
            raise ValueError("root_id must be a non-empty string")
        with self._lock:
            root = self._roots.pop(root_id.strip(), None)
            if root is None:
                return False
            try:
                self._save()
            except Exception:
                self._roots[root.id] = root
                raise
            return True

    # -- persistence -----------------------------------------------------
    def _load(self) -> None:
        path = self._path
        if not path.exists():
            return
        try:
            if path.stat().st_size > MAX_STATE_BYTES:
                raise WorkspaceGrantError("workspace grant file exceeds the size limit")
            document = json.loads(path.read_text(encoding="utf-8"))
        except WorkspaceGrantError:
            raise
        except (OSError, UnicodeError, json.JSONDecodeError) as exc:
            raise WorkspaceGrantError("workspace grant file is unreadable or invalid") from exc
        if not isinstance(document, dict):
            raise WorkspaceGrantError("workspace grant file must be a JSON object")
        if document.get("schema_version") != CURRENT_SCHEMA_VERSION:
            raise WorkspaceGrantError("unsupported workspace grant schema version")
        roots = document.get("roots")
        if not isinstance(roots, list) or len(roots) > MAX_ROOTS:
            raise WorkspaceGrantError("workspace grant roots must be a bounded list")
        loaded: dict[str, WorkspaceRoot] = {}
        for item in roots:
            if not isinstance(item, dict) or set(item) != {"id", "label", "path", "created_at"}:
                raise WorkspaceGrantError("workspace grant entry has missing or unknown fields")
            if not all(isinstance(value, str) and value.strip() for value in item.values()):
                raise WorkspaceGrantError("workspace grant entry values must be non-empty strings")
            if item["id"] in loaded:
                raise WorkspaceGrantError("duplicate workspace grant identifier")
            loaded[item["id"]] = WorkspaceRoot(
                item["id"], item["label"], item["path"], item["created_at"]
            )
        self._roots = loaded

    def _save(self) -> None:
        document: dict[str, Any] = {
            "schema_version": CURRENT_SCHEMA_VERSION,
            "roots": [
                root.public_dict()
                for root in sorted(self._roots.values(), key=lambda item: item.id)
            ],
        }
        encoded = (json.dumps(document, ensure_ascii=False, indent=2, allow_nan=False) + "\n").encode(
            "utf-8"
        )
        if len(encoded) > MAX_STATE_BYTES:
            raise WorkspaceGrantError("workspace grant file exceeds the size limit")
        self._path.parent.mkdir(parents=True, exist_ok=True)
        temporary_name: str | None = None
        try:
            with tempfile.NamedTemporaryFile(
                mode="wb", prefix=f".{self._path.name}.", suffix=".tmp",
                dir=self._path.parent, delete=False,
            ) as temporary:
                temporary_name = temporary.name
                temporary.write(encoded)
                temporary.flush()
                os.fsync(temporary.fileno())
            os.replace(temporary_name, self._path)
            temporary_name = None
        except OSError as exc:
            raise WorkspaceGrantError("could not save workspace grants") from exc
        finally:
            if temporary_name is not None:
                try:
                    os.unlink(temporary_name)
                except OSError:
                    pass
