from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from hlna.security import (
    ActionRequest,
    CapabilityBroker,
    Effect,
    PolicyEngine,
    PolicyRule,
    Risk,
)
from hlna.security.audit import MemoryAuditSink, SQLiteAuditSink


def request(
    *,
    operation: str = "read",
    arguments: dict | None = None,
    risk: Risk = Risk.READ,
    interactive: bool = True,
) -> ActionRequest:
    return ActionRequest(
        tool_id="workspace.files",
        operation=operation,
        arguments=arguments or {"path": "notes/today.md"},
        risk=risk,
        target="workspace:current",
        workspace="current",
        interactive=interactive,
        request_id="test-request-001",
    )


class CapabilityBrokerTests(unittest.TestCase):
    def setUp(self) -> None:
        self.audit = MemoryAuditSink()
        self.policy = PolicyEngine(
            [
                PolicyRule(
                    "workspace.files",
                    "read",
                    Effect.ALLOW,
                    Risk.READ,
                    "Read-only workspace access is explicitly enabled.",
                ),
                PolicyRule(
                    "workspace.files",
                    "write",
                    Effect.ASK,
                    Risk.WRITE,
                    "Workspace writes require approval.",
                ),
            ]
        )
        self.broker = CapabilityBroker(
            self.policy, self.audit, signing_key=b"x" * 32
        )

    def test_unknown_tool_is_blocked(self) -> None:
        result = self.broker.authorize(
            ActionRequest(
                "unknown.tool", "run", {}, Risk.UNKNOWN, request_id="unknown-1"
            )
        )
        self.assertEqual(result.effect, Effect.BLOCK)

    def test_exact_read_rule_allows(self) -> None:
        result = self.broker.authorize(request())
        self.assertEqual(result.effect, Effect.ALLOW)

    def test_risk_above_rule_ceiling_is_blocked(self) -> None:
        result = self.broker.authorize(request(risk=Risk.WRITE))
        self.assertEqual(result.effect, Effect.BLOCK)

    def test_ask_rule_waits_for_approval(self) -> None:
        proposed = request(operation="write", arguments={"path": "notes/today.md", "text": "hello"}, risk=Risk.WRITE)
        result = self.broker.authorize(proposed)
        self.assertEqual(result.effect, Effect.ASK)

    def test_background_ask_fails_closed(self) -> None:
        proposed = request(operation="write", risk=Risk.WRITE, interactive=False)
        result = self.broker.authorize(proposed)
        self.assertEqual(result.effect, Effect.BLOCK)

    def test_approval_is_exact_and_one_time(self) -> None:
        proposed = request(operation="write", arguments={"path": "notes/today.md", "text": "hello"}, risk=Risk.WRITE)
        token = self.broker.approve(proposed, approved_by="local-user")
        first = self.broker.authorize(proposed, token)
        second = self.broker.authorize(proposed, token)
        self.assertEqual(first.effect, Effect.ALLOW)
        self.assertEqual(second.effect, Effect.BLOCK)
        self.assertEqual(self.audit.events()[-2].approved_by, "local-user")

    def test_changed_arguments_invalidate_approval(self) -> None:
        proposed = request(operation="write", arguments={"path": "notes/today.md", "text": "hello"}, risk=Risk.WRITE)
        token = self.broker.approve(proposed, approved_by="local-user")
        changed = request(operation="write", arguments={"path": "notes/other.md", "text": "hello"}, risk=Risk.WRITE)
        result = self.broker.authorize(changed, token)
        self.assertEqual(result.effect, Effect.BLOCK)

    def test_request_arguments_are_deeply_immutable_snapshots(self) -> None:
        original = {"nested": {"items": ["one"]}}
        proposed = request(arguments=original)
        original["nested"]["items"].append("two")
        self.assertEqual(proposed.arguments["nested"]["items"], ("one",))
        with self.assertRaises(TypeError):
            proposed.arguments["nested"]["new"] = "value"

    def test_non_json_arguments_are_rejected(self) -> None:
        with self.assertRaises(ValueError):
            request(arguments={"bad": object()})

    def test_decisions_are_audited_without_raw_arguments(self) -> None:
        self.broker.authorize(request())
        event = self.audit.events()[-1]
        self.assertEqual(event.effect, "allow")
        self.assertFalse(hasattr(event, "arguments"))
        self.assertFalse(hasattr(event, "target"))

    def test_sqlite_audit_sink_persists_events(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "audit.sqlite3"
            sink = SQLiteAuditSink(path)
            broker = CapabilityBroker(self.policy, sink, signing_key=b"y" * 32)
            broker.authorize(request())
            sink.close()
            import sqlite3

            from contextlib import closing

            with closing(sqlite3.connect(path)) as connection:
                with connection:
                    count = connection.execute(
                        "SELECT COUNT(*) FROM capability_events"
                    ).fetchone()[0]
            self.assertEqual(count, 1)


if __name__ == "__main__":
    unittest.main()
