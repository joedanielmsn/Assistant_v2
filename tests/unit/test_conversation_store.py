from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from hlna.storage import ConversationNotFoundError, SQLiteConversationStore


class SQLiteConversationStoreTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.database = Path(self.temp_dir.name) / "nested" / "chat.sqlite3"
        self.store = SQLiteConversationStore(self.database)

    def tearDown(self) -> None:
        self.store.close()
        self.temp_dir.cleanup()

    def test_create_append_and_reopen_conversation(self) -> None:
        conversation = self.store.create_conversation(title="First chat")
        first = self.store.append_message(conversation.id, "user", "Hello")
        second = self.store.append_message(conversation.id, "assistant", "Hi there")
        self.assertLess(first.sequence, second.sequence)
        self.assertEqual(
            [message.content for message in self.store.get_messages(conversation.id)],
            ["Hello", "Hi there"],
        )
        self.assertGreaterEqual(
            self.store.get_conversation(conversation.id).updated_at,
            conversation.created_at,
        )
        self.store.close()
        reopened = SQLiteConversationStore(self.database)
        try:
            self.assertEqual(
                [message.role for message in reopened.get_messages(conversation.id)],
                ["user", "assistant"],
            )
        finally:
            reopened.close()

    def test_conversation_list_orders_by_recent_activity(self) -> None:
        older = self.store.create_conversation(title="Older")
        newer = self.store.create_conversation(title="Newer")
        self.store.append_message(older.id, "user", "Activity")
        listed = self.store.list_conversations()
        self.assertEqual({item.id for item in listed}, {older.id, newer.id})
        self.assertEqual(listed[0].id, older.id)

    def test_pagination_returns_older_messages_in_chronological_order(self) -> None:
        conversation = self.store.create_conversation()
        messages = [
            self.store.append_message(conversation.id, "user", f"message {i}")
            for i in range(5)
        ]
        page = self.store.get_messages(
            conversation.id, limit=2, before_sequence=messages[4].sequence
        )
        self.assertEqual([item.content for item in page], ["message 2", "message 3"])

    def test_missing_conversation_is_reported(self) -> None:
        with self.assertRaises(ConversationNotFoundError):
            self.store.get_messages("missing")

    def test_invalid_roles_and_empty_messages_are_rejected(self) -> None:
        conversation = self.store.create_conversation()
        with self.assertRaises(ValueError):
            self.store.append_message(conversation.id, "tool", "not supported")
        with self.assertRaises(ValueError):
            self.store.append_message(conversation.id, "user", "  ")

    def test_duplicate_message_id_does_not_overwrite_history(self) -> None:
        conversation = self.store.create_conversation()
        self.store.append_message(
            conversation.id, "user", "first", message_id="stable-message"
        )
        with self.assertRaises(Exception):
            self.store.append_message(
                conversation.id, "assistant", "second", message_id="stable-message"
            )
        self.assertEqual(
            [item.content for item in self.store.get_messages(conversation.id)],
            ["first"],
        )


if __name__ == "__main__":
    unittest.main()
