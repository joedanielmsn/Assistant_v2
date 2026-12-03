"""Small SQLite conversation store for HLNA's local-first chat history.

This module stores conversation metadata and plain-text chat messages only.
It does not store provider credentials, raw tool arguments, attachments, or
model-generated execution instructions.
"""

from __future__ import annotations

import sqlite3
import threading
import uuid
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path


_ROLES = frozenset({"system", "user", "assistant"})


class ConversationNotFoundError(LookupError):
    """Raised when a conversation identifier does not exist."""


@dataclass(frozen=True, slots=True)
class Conversation:
    id: str
    title: str | None
    created_at: str
    updated_at: str


@dataclass(frozen=True, slots=True)
class Message:
    id: str
    conversation_id: str
    role: str
    content: str
    created_at: str
    sequence: int


def _utc_now(*, after: str | None = None) -> str:
    now = datetime.now(timezone.utc)
    if after is not None:
        previous = datetime.fromisoformat(after)
        if now <= previous:
            now = previous + timedelta(microseconds=1)
    return now.isoformat(timespec="microseconds")


def _validate_identifier(value: str, field: str) -> str:
    if not isinstance(value, str) or not value.strip() or len(value) > 128:
        raise ValueError(f"{field} must be a non-empty string of at most 128 characters")
    return value


class SQLiteConversationStore:
    """Thread-safe SQLite store with atomic message and activity updates."""

    def __init__(self, database_path: str | Path) -> None:
        raw_path = str(database_path)
        if not raw_path:
            raise ValueError("database_path must not be empty")
        if raw_path != ":memory:":
            expanded_path = Path(raw_path).expanduser()
            expanded_path.parent.mkdir(parents=True, exist_ok=True)
            raw_path = str(expanded_path)
        self._lock = threading.RLock()
        self._closed = False
        self._connection = sqlite3.connect(
            raw_path, timeout=10.0, check_same_thread=False
        )
        self._connection.row_factory = sqlite3.Row
        with self._lock:
            self._connection.execute("PRAGMA foreign_keys = ON")
            self._connection.execute("PRAGMA journal_mode = WAL")
            self._connection.execute("PRAGMA synchronous = FULL")
            self._connection.executescript(
                """
                CREATE TABLE IF NOT EXISTS conversations (
                    id TEXT PRIMARY KEY,
                    title TEXT,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS messages (
                    sequence INTEGER PRIMARY KEY AUTOINCREMENT,
                    id TEXT NOT NULL UNIQUE,
                    conversation_id TEXT NOT NULL
                        REFERENCES conversations(id) ON DELETE CASCADE,
                    role TEXT NOT NULL CHECK (role IN ('system', 'user', 'assistant')),
                    content TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );
                CREATE INDEX IF NOT EXISTS messages_by_conversation
                    ON messages(conversation_id, sequence);
                CREATE INDEX IF NOT EXISTS conversations_by_activity
                    ON conversations(updated_at DESC, id);
                """
            )
            self._connection.commit()

    def create_conversation(
        self, *, title: str | None = None, conversation_id: str | None = None
    ) -> Conversation:
        if title is not None and not isinstance(title, str):
            raise TypeError("title must be a string or None")
        if title is not None and len(title) > 200:
            raise ValueError("title must be at most 200 characters")
        identifier = _validate_identifier(
            conversation_id or str(uuid.uuid4()), "conversation_id"
        )
        now = _utc_now()
        with self._lock:
            self._ensure_open()
            self._connection.execute(
                "INSERT INTO conversations (id, title, created_at, updated_at) VALUES (?, ?, ?, ?)",
                (identifier, title, now, now),
            )
            self._connection.commit()
        return Conversation(identifier, title, now, now)

    def get_conversation(self, conversation_id: str) -> Conversation:
        identifier = _validate_identifier(conversation_id, "conversation_id")
        with self._lock:
            self._ensure_open()
            row = self._connection.execute(
                "SELECT id, title, created_at, updated_at FROM conversations WHERE id = ?",
                (identifier,),
            ).fetchone()
        if row is None:
            raise ConversationNotFoundError(identifier)
        return Conversation(row["id"], row["title"], row["created_at"], row["updated_at"])

    def list_conversations(self, *, limit: int = 50) -> tuple[Conversation, ...]:
        if not 1 <= limit <= 500:
            raise ValueError("limit must be between 1 and 500")
        with self._lock:
            self._ensure_open()
            rows = self._connection.execute(
                """
                SELECT id, title, created_at, updated_at
                FROM conversations ORDER BY updated_at DESC, id LIMIT ?
                """,
                (limit,),
            ).fetchall()
        return tuple(
            Conversation(row["id"], row["title"], row["created_at"], row["updated_at"])
            for row in rows
        )

    def append_message(
        self,
        conversation_id: str,
        role: str,
        content: str,
        *,
        message_id: str | None = None,
    ) -> Message:
        identifier = _validate_identifier(conversation_id, "conversation_id")
        if role not in _ROLES:
            raise ValueError("role must be system, user or assistant")
        if not isinstance(content, str):
            raise TypeError("content must be a string")
        if not content.strip():
            raise ValueError("content must not be empty")
        msg_id = _validate_identifier(message_id or str(uuid.uuid4()), "message_id")
        with self._lock:
            self._ensure_open()
            try:
                self._connection.execute("BEGIN IMMEDIATE")
                existing = self._connection.execute(
                    "SELECT updated_at FROM conversations WHERE id = ?", (identifier,)
                ).fetchone()
                if existing is None:
                    raise ConversationNotFoundError(identifier)
                now = _utc_now(after=existing["updated_at"])
                cursor = self._connection.execute(
                    """
                    INSERT INTO messages (id, conversation_id, role, content, created_at)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (msg_id, identifier, role, content, now),
                )
                self._connection.execute(
                    "UPDATE conversations SET updated_at = ? WHERE id = ?",
                    (now, identifier),
                )
                sequence = int(cursor.lastrowid)
                self._connection.commit()
            except Exception:
                self._connection.rollback()
                raise
        return Message(msg_id, identifier, role, content, now, sequence)

    def get_messages(
        self, conversation_id: str, *, limit: int = 500, before_sequence: int | None = None
    ) -> tuple[Message, ...]:
        identifier = _validate_identifier(conversation_id, "conversation_id")
        if not 1 <= limit <= 5000:
            raise ValueError("limit must be between 1 and 5000")
        if before_sequence is not None and before_sequence < 1:
            raise ValueError("before_sequence must be positive")
        with self._lock:
            self._ensure_open()
            exists = self._connection.execute(
                "SELECT 1 FROM conversations WHERE id = ?", (identifier,)
            ).fetchone()
            if exists is None:
                raise ConversationNotFoundError(identifier)
            if before_sequence is None:
                rows = self._connection.execute(
                    """
                    SELECT id, conversation_id, role, content, created_at, sequence
                    FROM messages WHERE conversation_id = ?
                    ORDER BY sequence DESC LIMIT ?
                    """,
                    (identifier, limit),
                ).fetchall()
            else:
                rows = self._connection.execute(
                    """
                    SELECT id, conversation_id, role, content, created_at, sequence
                    FROM messages WHERE conversation_id = ? AND sequence < ?
                    ORDER BY sequence DESC LIMIT ?
                    """,
                    (identifier, before_sequence, limit),
                ).fetchall()
        return tuple(
            Message(
                row["id"], row["conversation_id"], row["role"],
                row["content"], row["created_at"], row["sequence"]
            )
            for row in reversed(rows)
        )

    def close(self) -> None:
        with self._lock:
            if not self._closed:
                self._connection.close()
                self._closed = True

    def _ensure_open(self) -> None:
        if self._closed:
            raise RuntimeError("conversation store is closed")

    def __enter__(self) -> "SQLiteConversationStore":
        self._ensure_open()
        return self

    def __exit__(self, *_: object) -> None:
        self.close()
