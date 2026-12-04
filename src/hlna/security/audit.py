"""Minimal local audit sinks for capability decisions."""

from __future__ import annotations

import sqlite3
import threading
from pathlib import Path
from typing import Protocol

from .contracts import AuditEvent


class AuditSink(Protocol):
    def append(self, event: AuditEvent) -> None: ...


class QueryableAuditSink(AuditSink, Protocol):
    """A sink the trusted host may read back for the activity surface."""

    def recent(self, *, limit: int = 50) -> tuple[AuditEvent, ...]: ...


class MemoryAuditSink:
    """Thread-safe sink for tests and short-lived host sessions."""

    def __init__(self) -> None:
        self._events: list[AuditEvent] = []
        self._lock = threading.Lock()

    def append(self, event: AuditEvent) -> None:
        with self._lock:
            self._events.append(event)

    def events(self) -> tuple[AuditEvent, ...]:
        with self._lock:
            return tuple(self._events)


class SQLiteAuditSink:
    """Append-only decision journal; never stores raw arguments or secrets."""

    def __init__(self, database_path: str | Path) -> None:
        self._path = Path(database_path)
        self._path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.Lock()
        self._connection = sqlite3.connect(self._path, check_same_thread=False)
        self._connection.execute("PRAGMA journal_mode=WAL")
        self._connection.execute("PRAGMA synchronous=FULL")
        self._connection.execute(
            """
            CREATE TABLE IF NOT EXISTS capability_events (
                sequence INTEGER PRIMARY KEY AUTOINCREMENT,
                occurred_at REAL NOT NULL,
                request_id TEXT NOT NULL,
                tool_id TEXT NOT NULL,
                operation TEXT NOT NULL,
                risk TEXT NOT NULL,
                effect TEXT NOT NULL,
                reason TEXT NOT NULL,
                fingerprint TEXT NOT NULL,
                agent_id TEXT NOT NULL,
                mission_id TEXT,
                approved_by TEXT
            )
            """
        )
        self._connection.executescript(
            """
            CREATE TRIGGER IF NOT EXISTS capability_events_no_update
            BEFORE UPDATE ON capability_events
            BEGIN SELECT RAISE(ABORT, 'capability audit events are immutable'); END;
            CREATE TRIGGER IF NOT EXISTS capability_events_no_delete
            BEFORE DELETE ON capability_events
            BEGIN SELECT RAISE(ABORT, 'capability audit events are immutable'); END;
            """
        )
        self._connection.commit()

    def append(self, event: AuditEvent) -> None:
        with self._lock:
            self._connection.execute(
                """
                INSERT INTO capability_events (
                    occurred_at, request_id, tool_id, operation, risk, effect,
                    reason, fingerprint, agent_id, mission_id, approved_by
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    event.occurred_at,
                    event.request_id,
                    event.tool_id,
                    event.operation,
                    event.risk,
                    event.effect,
                    event.reason,
                    event.fingerprint,
                    event.agent_id,
                    event.mission_id,
                    event.approved_by,
                ),
            )
            self._connection.commit()

    def recent(self, *, limit: int = 50) -> tuple[AuditEvent, ...]:
        """Return the newest decisions for the trusted UI, without raw arguments."""
        if type(limit) is not int or not 1 <= limit <= 200:
            raise ValueError("limit must be an integer between 1 and 200")
        with self._lock:
            rows = self._connection.execute(
                """
                SELECT occurred_at, request_id, tool_id, operation, risk, effect,
                       reason, fingerprint, agent_id, mission_id, approved_by
                FROM capability_events ORDER BY sequence DESC LIMIT ?
                """,
                (limit,),
            ).fetchall()
        return tuple(
            AuditEvent(
                occurred_at=row[0],
                request_id=row[1],
                tool_id=row[2],
                operation=row[3],
                risk=row[4],
                effect=row[5],
                reason=row[6],
                fingerprint=row[7],
                agent_id=row[8],
                mission_id=row[9],
                approved_by=row[10],
            )
            for row in rows
        )

    def close(self) -> None:
        with self._lock:
            self._connection.close()
