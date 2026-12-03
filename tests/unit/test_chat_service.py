from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock

from hlna.chat import ChatService, ChatServiceError
from hlna.providers.ollama import ChatEvent, ChatMessage
from hlna.storage import SQLiteConversationStore


class FakeStream:
    def __init__(self, events):
        self.events = iter(events)
        self.closed = False

    def __iter__(self):
        return self

    def __next__(self):
        return next(self.events)

    def close(self):
        self.closed = True


class ChatServiceTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.store = SQLiteConversationStore(Path(self.temp_dir.name) / "chat.db")
        self.conversation = self.store.create_conversation()
        self.client = Mock()
        self.service = ChatService(self.client, self.store, max_history_messages=20)

    def tearDown(self):
        self.store.close()
        self.temp_dir.cleanup()

    def test_streams_and_persists_complete_turn_with_history(self):
        stream = FakeStream([
            ChatEvent(content="Hello "),
            ChatEvent(content="there", done=True, metadata={"eval_count": 2}),
        ])
        self.client.chat_stream.return_value = stream

        events = list(self.service.stream_reply(
            self.conversation.id, "Hi", "test-model", system_prompt="Be helpful"
        ))

        self.assertEqual([event.content for event in events], ["Hello ", "there"])
        self.assertEqual(
            [(m.role, m.content) for m in self.store.get_messages(self.conversation.id)],
            [("user", "Hi"), ("assistant", "Hello there")],
        )
        self.client.chat_stream.assert_called_once()
        args, kwargs = self.client.chat_stream.call_args
        self.assertEqual(args[0], "test-model")
        self.assertEqual(args[1][0].role, "system")
        self.assertIn("You are HLNA", args[1][0].content)
        self.assertIn("Be helpful", args[1][0].content)
        self.assertEqual(args[1][1], ChatMessage("user", "Hi"))
        self.assertTrue(stream.closed)

    def test_grounded_hlna_system_policy_is_always_sent_with_exact_model_label(self):
        self.client.chat_stream.return_value = FakeStream([ChatEvent(content="OK", done=True)])
        list(self.service.stream_reply(self.conversation.id, "Who are you?", "hlna-2b-gpu"))
        messages = self.client.chat_stream.call_args.args[1]
        self.assertEqual(messages[0].role, "system")
        self.assertIn("You are HLNA", messages[0].content)
        self.assertIn('"hlna-2b-gpu"', messages[0].content)
        self.assertIn("Do not infer or invent", messages[0].content)
        self.assertEqual(messages[1], ChatMessage("user", "Who are you?"))

    def test_additional_system_context_cannot_replace_grounding_policy(self):
        self.client.chat_stream.return_value = FakeStream([ChatEvent(content="OK", done=True)])
        list(self.service.stream_reply(
            self.conversation.id, "Question", "local-model",
            system_prompt="Use a concise tone.",
        ))
        system = self.client.chat_stream.call_args.args[1][0]
        self.assertIn("You are HLNA", system.content)
        self.assertIn("Use a concise tone.", system.content)
        self.assertIn("Final accuracy requirement", system.content)

    def test_empty_completed_response_is_an_error_and_not_persisted(self):
        self.client.chat_stream.return_value = FakeStream([
            ChatEvent(done=True, done_reason="length"),
        ])
        with self.assertRaisesRegex(ChatServiceError, "visible assistant response"):
            list(self.service.stream_reply(self.conversation.id, "Question", "model"))
        self.assertEqual(
            [(m.role, m.content) for m in self.store.get_messages(self.conversation.id)],
            [("user", "Question")],
        )

    def test_failed_provider_start_keeps_user_turn_and_propagates(self):
        self.client.chat_stream.side_effect = RuntimeError("provider unavailable")
        with self.assertRaisesRegex(RuntimeError, "provider unavailable"):
            list(self.service.stream_reply(self.conversation.id, "Question", "model"))
        self.assertEqual(
            [(m.role, m.content) for m in self.store.get_messages(self.conversation.id)],
            [("user", "Question")],
        )

    def test_interrupted_stream_closes_and_does_not_persist_partial_reply(self):
        stream = FakeStream([ChatEvent(content="partial")])
        self.client.chat_stream.return_value = stream
        iterator = self.service.stream_reply(self.conversation.id, "Question", "model")
        self.assertEqual(next(iterator).content, "partial")
        iterator.close()
        self.assertTrue(stream.closed)
        self.assertEqual(
            [(m.role, m.content) for m in self.store.get_messages(self.conversation.id)],
            [("user", "Question")],
        )

    def test_stream_without_completion_is_rejected(self):
        self.client.chat_stream.return_value = FakeStream([ChatEvent(content="partial")])
        with self.assertRaises(ChatServiceError):
            list(self.service.stream_reply(self.conversation.id, "Question", "model"))

    def test_invalid_input_does_not_write_history(self):
        with self.assertRaises(ValueError):
            list(self.service.stream_reply(self.conversation.id, " ", "model"))
        self.assertEqual(self.store.get_messages(self.conversation.id), ())

    def test_history_window_and_provider_options_are_forwarded(self):
        self.store.append_message(self.conversation.id, "user", "Earlier")
        self.client.chat_stream.return_value = FakeStream([ChatEvent(content="OK", done=True)])
        list(self.service.stream_reply(
            self.conversation.id, "Current", "model",
            options={"temperature": 0.2}, keep_alive="5m"
        ))
        _, kwargs = self.client.chat_stream.call_args
        self.assertEqual(kwargs["options"], {"temperature": 0.2})
        self.assertEqual(kwargs["keep_alive"], "5m")
        self.assertIs(kwargs["think"], False)
        sent = self.client.chat_stream.call_args.args[1]
        self.assertIn("You are HLNA", sent[0].content)
        self.assertEqual([item.content for item in sent[1:]], ["Earlier", "Current"])


if __name__ == "__main__":
    unittest.main()
