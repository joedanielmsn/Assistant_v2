"""Small SQLite store for explicit, user-owned HLNA memory.

Memory is deliberately *not* written by the model in this slice. Every entry is
created, edited or deleted by the user through host-owned commands, so HLNA
cannot silently accumulate claims about the person it serves. Retrieval is a
deterministic local lexical score with no model call, no network access and a
bounded output, and the prompt injection path labels the results as data that
may be outdated rather than instructions.
"""

from __future__ import annotations

import json
import re
import sqlite3
import threading
import uuid
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

from hlna.discovery import CapabilityDocument, search_capabilities

MEMORY_KINDS = ("preference", "fact", "project")
MAX_MEMORIES = 2000
MAX_CONTENT_CHARS = 1000
MAX_TAGS = 8
MAX_TAG_CHARS = 32
MAX_ID_CHARS = 128
# The shared lexical ranker is deliberately bounded to a handful of results.
MAX_SEARCH_RESULTS = 5
DEFAULT_RECALL_LIMIT = 5
MAX_RECALL_CHARS = 2000

_TAG = re.compile(r"^[a-z0-9][a-z0-9._-]{0,31}$")
_CONTROL = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")


class MemoryNotFoundError(LookupError):
    """Raised when a memory identifier does not exist."""


@dataclass(frozen=True, slots=True)
class Memory:
    id: str
    kind: str
    content: str
    tags: tuple[str, ...]
    source: str
    created_at: str
    updated_at: str
    used_count: int
    last_used_at: str | None

    def public_dict(self) -> dict[str, object]:
        return {
            "id": self.id,
            "kind": self.kind,
            "content": self.content,
            "tags": list(self.tags),
            "source": self.source,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
            "used_count": self.used_count,
        }


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="microseconds")


def _validate_id(value: str) -> str:
    if not isinstance(value, str) or not value.strip() or len(value) > MAX_ID_CHARS:
        raise ValueError("memory_id must be a non-empty string of at most 128 characters")
    if _CONTROL.search(value):
        raise ValueError("memory_id must not contain control characters")
    return value


def _validate_kind(kind: str) -> str:
    if kind not in MEMORY_KINDS:
        raise ValueError("kind must be one of: " + ", ".join(MEMORY_KINDS))
    return kind


def _validate_content(content: str) -> str:
    if not isinstance(content, str):
        raise TypeError("content must be a string")
    cleaned = content.strip()
    if not cleaned:
        raise ValueError("content must not be empty")
    if len(cleaned) > MAX_CONTENT_CHARS:
        raise ValueError(f"content must be at most {MAX_CONTENT_CHARS} characters")
    if _CONTROL.search(cleaned):
        raise ValueError("content must not contain control characters")
    return cleaned


def _validate_tags(tags: object) -> tuple[str, ...]:
    if tags is None:
        return ()
    if isinstance(tags, str):
        items = [item for item in re.split(r"[,\s]+", tags) if item]
    elif isinstance(tags, (list, tuple)):
        items = list(tags)
    else:
        raise TypeError("tags must be a list of strings")
    if len(items) > MAX_TAGS:
        raise ValueError(f"at most {MAX_TAGS} tags are allowed")
    result: list[str] = []
    for item in items:
        if not isinstance(item, str):
            raise TypeError("tags must contain strings")
        tag = item.strip().lower()
        if not _TAG.fullmatch(tag):
            raise ValueError(
                "tags must be lowercase words of at most 32 characters using letters, "
                "digits, dot, dash or underscore"
            )
        if tag not in result:
            result.append(tag)
    return tuple(result)


def _row_to_memory(row: sqlite3.Row) -> Memory:
    try:
        tags = tuple(json.loads(row["tags"])) if row["tags"] else ()
    except (TypeError, ValueError):
        tags = ()
    return Memory(
        id=row["id"],
        kind=row["kind"],
        content=row["content"],
        tags=tuple(tag for tag in tags if isinstance(tag, str)),
        source=row["source"],
        created_at=row["created_at"],
        updated_at=row["updated_at"],
        used_count=int(row["used_count"]),
        last_used_at=row["last_used_at"],
    )


class SQLiteMemoryStore:
    """Thread-safe, bounded, local memory with deterministic lexical retrieval."""

    def __init__(self, database_path: str | Path) -> None:
        raw_path = str(database_path)
        if not raw_path:
            raise ValueError("database_path must not be empty")
        if raw_path != ":memory:":
            expanded = Path(raw_path).expanduser()
            expanded.parent.mkdir(parents=True, exist_ok=True)
            raw_path = str(expanded)
        self._lock = threading.RLock()
        self._closed = False
        self._connection = sqlite3.connect(raw_path, timeout=10.0, check_same_thread=False)
        self._connection.row_factory = sqlite3.Row
        with self._lock:
            self._connection.execute("PRAGMA journal_mode = WAL")
            self._connection.execute("PRAGMA synchronous = FULL")
            self._connection.executescript(
                """
                CREATE TABLE IF NOT EXISTS memories (
                    id TEXT PRIMARY KEY,
                    kind TEXT NOT NULL
                        CHECK (kind IN ('preference', 'fact', 'project')),
                    content TEXT NOT NULL,
                    tags TEXT NOT NULL DEFAULT '[]',
                    source TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    used_count INTEGER NOT NULL DEFAULT 0,
                    last_used_at TEXT
                );
                CREATE INDEX IF NOT EXISTS memories_by_kind
                    ON memories(kind, updated_at DESC, id);
                """
            )
            self._connection.commit()

    def add(
        self,
        content: str,
        *,
        kind: str = "fact",
        tags: object = (),
        memory_id: str | None = None,
    ) -> Memory:
        cleaned = _validate_content(content)
        kind_value = _validate_kind(kind)
        tag_values = _validate_tags(tags)
        identifier = _validate_id(memory_id or str(uuid.uuid4()))
        now = _now()
        with self._lock:
            self._ensure_open()
            count = int(self._connection.execute("SELECT COUNT(*) FROM memories").fetchone()[0])
            if count >= MAX_MEMORIES:
                raise ValueError(f"memory is full ({MAX_MEMORIES} entries); delete some first")
            try:
                self._connection.execute(
                    """
                    INSERT INTO memories
                        (id, kind, content, tags, source, created_at, updated_at, used_count)
                    VALUES (?, ?, ?, ?, 'user', ?, ?, 0)
                    """,
                    (identifier, kind_value, cleaned, json.dumps(list(tag_values)), now, now),
                )
                self._connection.commit()
            except Exception:
                self._connection.rollback()
                raise
        return Memory(
            id=identifier,
            kind=kind_value,
            content=cleaned,
            tags=tag_values,
            source="user",
            created_at=now,
            updated_at=now,
            used_count=0,
            last_used_at=None,
        )

    def get(self, memory_id: str) -> Memory:
        identifier = _validate_id(memory_id)
        with self._lock:
            self._ensure_open()
            row = self._connection.execute(
                "SELECT * FROM memories WHERE id = ?", (identifier,)
            ).fetchone()
        if row is None:
            raise MemoryNotFoundError(identifier)
        return _row_to_memory(row)

    def list(self, *, kind: str | None = None, limit: int = 100) -> tuple[Memory, ...]:
        if kind is not None:
            _validate_kind(kind)
        if type(limit) is not int or not 1 <= limit <= MAX_MEMORIES:
            raise ValueError(f"limit must be an integer between 1 and {MAX_MEMORIES}")
        query = "SELECT * FROM memories"
        parameters: list[object] = []
        if kind is not None:
            query += " WHERE kind = ?"
            parameters.append(kind)
        query += " ORDER BY updated_at DESC, id LIMIT ?"
        parameters.append(limit)
        with self._lock:
            self._ensure_open()
            rows = self._connection.execute(query, parameters).fetchall()
        return tuple(_row_to_memory(row) for row in rows)

    def count(self) -> int:
        with self._lock:
            self._ensure_open()
            return int(self._connection.execute("SELECT COUNT(*) FROM memories").fetchone()[0])

    def search(
        self, query: str, *, limit: int = DEFAULT_RECALL_LIMIT, kind: str | None = None
    ) -> tuple[Memory, ...]:
        """Rank stored entries with the shared local lexical ranker.

        This reuses the vendored, deterministic discovery search (word forms and
        BM25-style scoring) so memory retrieval matches "editor" against
        "editing" without a model call, an embedding model or a network request.
        """
        if not isinstance(query, str):
            raise TypeError("query must be a string")
        if type(limit) is not int or not 1 <= limit <= MAX_SEARCH_RESULTS:
            raise ValueError(f"limit must be an integer between 1 and {MAX_SEARCH_RESULTS}")
        if kind is not None:
            _validate_kind(kind)
        candidates = self.list(kind=kind, limit=MAX_MEMORIES)
        if not candidates:
            return ()
        by_id = {item.id: item for item in candidates}
        documents = [
            CapabilityDocument(
                canonical_id=item.id,
                name=item.kind,
                source=item.source,
                description=item.content,
                tags=item.tags,
            )
            for item in candidates
        ]
        matches = search_capabilities(documents, query, limit=limit)
        return tuple(by_id[document.canonical_id] for document in matches)

    def update(
        self,
        memory_id: str,
        *,
        content: str | None = None,
        kind: str | None = None,
        tags: object = None,
    ) -> Memory:
        identifier = _validate_id(memory_id)
        if content is None and kind is None and tags is None:
            raise ValueError("update requires content, kind or tags")
        current = self.get(identifier)
        new_content = _validate_content(content) if content is not None else current.content
        new_kind = _validate_kind(kind) if kind is not None else current.kind
        new_tags = _validate_tags(tags) if tags is not None else current.tags
        now = _now()
        with self._lock:
            self._ensure_open()
            try:
                self._connection.execute(
                    """
                    UPDATE memories
                    SET kind = ?, content = ?, tags = ?, updated_at = ?
                    WHERE id = ?
                    """,
                    (new_kind, new_content, json.dumps(list(new_tags)), now, identifier),
                )
                self._connection.commit()
            except Exception:
                self._connection.rollback()
                raise
        return Memory(
            id=identifier,
            kind=new_kind,
            content=new_content,
            tags=new_tags,
            source=current.source,
            created_at=current.created_at,
            updated_at=now,
            used_count=current.used_count,
            last_used_at=current.last_used_at,
        )

    def delete(self, memory_id: str) -> bool:
        identifier = _validate_id(memory_id)
        with self._lock:
            self._ensure_open()
            cursor = self._connection.execute("DELETE FROM memories WHERE id = ?", (identifier,))
            self._connection.commit()
            return cursor.rowcount > 0

    def clear(self, *, kind: str | None = None) -> int:
        if kind is not None:
            _validate_kind(kind)
        with self._lock:
            self._ensure_open()
            if kind is None:
                cursor = self._connection.execute("DELETE FROM memories")
            else:
                cursor = self._connection.execute("DELETE FROM memories WHERE kind = ?", (kind,))
            self._connection.commit()
            return int(cursor.rowcount)

    def mark_used(self, memory_ids: tuple[str, ...]) -> None:
        if not memory_ids:
            return
        validated = [_validate_id(memory_id) for memory_id in memory_ids]
        now = _now()
        with self._lock:
            self._ensure_open()
            try:
                self._connection.executemany(
                    """
                    UPDATE memories
                    SET used_count = used_count + 1, last_used_at = ?
                    WHERE id = ?
                    """,
                    [(now, memory_id) for memory_id in validated],
                )
                self._connection.commit()
            except Exception:
                self._connection.rollback()
                raise

    def recall_for_prompt(
        self, query: str, *, limit: int = DEFAULT_RECALL_LIMIT
    ) -> str | None:
        """Return a bounded, labelled block of relevant saved notes, or None."""
        matches = self.search(query, limit=limit)
        if not matches:
            return None
        lines: list[str] = []
        used: list[str] = []
        total = 0
        for item in matches:
            tags = f" [tags: {', '.join(item.tags)}]" if item.tags else ""
            line = f"- ({item.kind}) {item.content}{tags}"
            if total + len(line) + 1 > MAX_RECALL_CHARS:
                break
            lines.append(line)
            used.append(item.id)
            total += len(line) + 1
        if not lines:
            return None
        self.mark_used(tuple(used))
        return "\n".join(lines)

    def close(self) -> None:
        with self._lock:
            if not self._closed:
                self._connection.close()
                self._closed = True

    def _ensure_open(self) -> None:
        if self._closed:
            raise RuntimeError("memory store is closed")

    def __enter__(self) -> "SQLiteMemoryStore":
        self._ensure_open()
        return self

    def __exit__(self, *_: object) -> None:
        self.close()
