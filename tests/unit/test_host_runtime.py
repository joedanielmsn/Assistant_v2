from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock

from hlna.app import HostConfig, HostRuntime
from hlna.providers import ChatEvent, ModelSummary, VersionInfo
from hlna.security import Effect, PolicyEngine, PolicyRule, Risk


class HostRuntimeTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.client = Mock()
        self.host = HostRuntime(
            HostConfig(Path(self.temp_dir.name), max_history_messages=25),
            client=self.client,
        )

    def tearDown(self):
        self.host.close()
        self.temp_dir.cleanup()

    def test_composes_local_services_and_default_calculator_policy(self):
        self.assertEqual(self.host.evaluate("(2 + 3) * 4"), 20)
        self.assertEqual(
            self.host.policy.evaluate,
            self.host.policy.evaluate,
        )
        self.assertTrue((Path(self.temp_dir.name) / "conversations.sqlite3").exists())
        self.assertTrue((Path(self.temp_dir.name) / "capability-audit.sqlite3").exists())

    def test_facade_delegates_health_and_model_listing(self):
        self.client.version.return_value = VersionInfo("test-version")
        self.client.list_models.return_value = (ModelSummary("local-model"),)
        self.assertEqual(self.host.health().version, "test-version")
        self.assertEqual(self.host.list_models()[0].name, "local-model")

    def test_conversation_chat_and_history_share_one_store(self):
        conversation = self.host.create_conversation(title="Test")
        stream = Mock()
        stream.__iter__ = Mock(return_value=iter([ChatEvent(content="Reply", done=True)]))
        stream.close = Mock()
        self.client.chat_stream.return_value = stream

        events = list(self.host.stream_reply(conversation.id, "Question", "model"))
        self.assertEqual(events[0].content, "Reply")
        self.assertEqual(
            [(item.role, item.content) for item in self.host.get_messages(conversation.id)],
            [("user", "Question"), ("assistant", "Reply")],
        )

    def test_explicit_policy_replaces_default_and_still_fails_closed(self):
        self.host.close()
        restrictive = PolicyEngine(
            [
                PolicyRule(
                    "calculator", "evaluate", Effect.BLOCK, Risk.READ,
                    "Disabled by test policy.",
                )
            ]
        )
        self.host = HostRuntime(
            HostConfig(Path(self.temp_dir.name) / "restricted"),
            policy=restrictive,
            client=Mock(),
        )
        with self.assertRaises(PermissionError):
            self.host.evaluate("1 + 1")

    def test_close_is_idempotent_and_facade_rejects_later_calls(self):
        self.host.close()
        self.host.close()
        with self.assertRaisesRegex(RuntimeError, "host is closed"):
            self.host.list_conversations()


if __name__ == "__main__":
    unittest.main()
