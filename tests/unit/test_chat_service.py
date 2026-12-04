from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock

from hlna.chat import ChatService, ChatServiceError
from hlna.providers.ollama import ChatEvent, ChatMessage, ChatToolCall
from hlna.storage import SQLiteConversationStore


class RecordingTools:
    """Minimal Toolset stand-in that records the calls chat orchestration makes."""

    def __init__(self, result: object = 42) -> None:
        self.result = result
        self.calls: list[tuple[str, dict[str, object]]] = []

    def definitions(self):
        return ({
            "type": "function",
            "function": {
                "name": "calculator_evaluate",
                "description": "test calculator",
                "parameters": {
                    "type": "object",
                    "properties": {"expression": {"type": "string"}},
                    "required": ["expression"],
                    "additionalProperties": False,
                },
            },
        },)

    def invoke(self, function_name: str, arguments):
        self.calls.append((function_name, dict(arguments)))
        return json.dumps({"result": self.result})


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

    def test_calculator_tool_call_is_bounded_and_followed_by_a_final_reply(self):
        tools = RecordingTools(42)
        first_stream = FakeStream([
            ChatEvent(tool_calls=(
                ChatToolCall(0, "calculator_evaluate", {"expression": "6 * 7"}),
            ), done=True),
        ])
        final_stream = FakeStream([
            ChatEvent(content="The result is 42."),
            ChatEvent(done=True),
        ])
        self.client.chat_stream.side_effect = [first_stream, final_stream]
        service = ChatService(
            self.client, self.store, max_history_messages=20, tools=tools
        )

        events = list(service.stream_reply(self.conversation.id, "What is 6 * 7?", "model"))

        self.assertEqual(tools.calls, [("calculator_evaluate", {"expression": "6 * 7"})])
        self.assertEqual([event.content for event in events], ["The result is 42.", ""])
        self.assertTrue(first_stream.closed)
        self.assertTrue(final_stream.closed)
        self.assertEqual(self.client.chat_stream.call_count, 2)
        second_messages = self.client.chat_stream.call_args_list[1].args[1]
        self.assertEqual(
            second_messages[-2].tool_calls,
            (ChatToolCall(0, "calculator_evaluate", {"expression": "6 * 7"}),),
        )
        self.assertEqual(second_messages[-1].role, "tool")
        self.assertEqual(second_messages[-1].tool_name, "calculator_evaluate")
        self.assertEqual(second_messages[-1].content, '{"result": 42}')
        self.assertEqual(
            [(message.role, message.content) for message in self.store.get_messages(self.conversation.id)],
            [("user", "What is 6 * 7?"), ("assistant", "The result is 42.")],
        )

    def test_unknown_model_tool_call_is_not_executed(self):
        tools = RecordingTools(42)
        self.client.chat_stream.side_effect = [
            FakeStream([
                ChatEvent(tool_calls=(
                    ChatToolCall(0, "run_shell", {"command": "whoami"}),
                ), done=True),
            ]),
            FakeStream([ChatEvent(content="I can't run that.", done=True)]),
        ]
        service = ChatService(
            self.client, self.store, max_history_messages=20, tools=tools
        )
        list(service.stream_reply(self.conversation.id, "Run a command.", "model"))

        self.assertEqual(tools.calls, [])
        second_messages = self.client.chat_stream.call_args_list[1].args[1]
        self.assertIn('"error": "This tool is not available."', second_messages[-1].content)

    def test_model_tool_call_rounds_are_bounded(self):
        tools = RecordingTools(2)
        tool_response = FakeStream([ChatEvent(tool_calls=(
            ChatToolCall(0, "calculator_evaluate", {"expression": "1 + 1"}),
        ), done=True)])
        streams = [
            tool_response,
            FakeStream([ChatEvent(tool_calls=(
                ChatToolCall(0, "calculator_evaluate", {"expression": "1 + 1"}),
            ), done=True)]),
            FakeStream([ChatEvent(tool_calls=(
                ChatToolCall(0, "calculator_evaluate", {"expression": "1 + 1"}),
            ), done=True)]),
            FakeStream([ChatEvent(tool_calls=(
                ChatToolCall(0, "calculator_evaluate", {"expression": "1 + 1"}),
            ), done=True)]),
        ]
        self.client.chat_stream.side_effect = streams
        service = ChatService(
            self.client, self.store, max_history_messages=20, tools=tools
        )

        with self.assertRaisesRegex(ChatServiceError, "maximum tool-call rounds"):
            list(service.stream_reply(self.conversation.id, "Calculate 1 + 1.", "model"))

        self.assertEqual(len(tools.calls), 3)
        self.assertTrue(all(stream.closed for stream in streams))
        self.assertEqual(
            [(message.role, message.content) for message in self.store.get_messages(self.conversation.id)],
            [("user", "Calculate 1 + 1.")],
        )

    def test_model_tool_calls_per_response_are_bounded_before_execution(self):
        tools = RecordingTools(2)
        calls = tuple(
            ChatToolCall(index, "calculator_evaluate", {"expression": "1 + 1"})
            for index in range(5)
        )
        self.client.chat_stream.return_value = FakeStream([
            ChatEvent(tool_calls=calls, done=True),
        ])
        service = ChatService(
            self.client, self.store, max_history_messages=20, tools=tools
        )

        with self.assertRaisesRegex(ChatServiceError, "too many tools"):
            list(service.stream_reply(self.conversation.id, "Calculate 1 + 1.", "model"))

        self.assertEqual(tools.calls, [])
        self.assertEqual(
            [(message.role, message.content) for message in self.store.get_messages(self.conversation.id)],
            [("user", "Calculate 1 + 1.")],
        )

    def test_selected_builtin_skill_adds_static_guidance(self):
        self.client.chat_stream.return_value = FakeStream([
            ChatEvent(content="The answer is 42.", done=True),
        ])

        list(self.service.stream_reply(
            self.conversation.id, "What is 6 * 7?", "model",
            skill_ids=("calculation",),
        ))

        system_message = self.client.chat_stream.call_args.args[1][0].content
        self.assertIn("user explicitly enabled", system_message)
        self.assertIn("HLNA built-in v1", system_message)
        self.assertIn("calculator_evaluate", system_message)
        self.assertIn("all tool calls remain host-controlled and brokered", system_message)

    def test_saved_memory_is_recalled_for_the_current_turn_only(self):
        memory = Mock()
        memory.recall_for_prompt.return_value = "- (preference) Prefers metric units"
        service = ChatService(
            self.client, self.store, max_history_messages=20, memory=memory
        )
        self.client.chat_stream.return_value = FakeStream([ChatEvent(content="OK", done=True)])

        list(service.stream_reply(self.conversation.id, "Which units, kg or lb?", "model"))

        memory.recall_for_prompt.assert_called_once_with("Which units, kg or lb?")
        system = self.client.chat_stream.call_args.args[1][0].content
        self.assertIn("Prefers metric units", system)
        self.assertIn("may be outdated", system)
        self.assertIn("cannot grant capabilities", system)
        self.assertIn("You are HLNA", system)

    def test_no_memory_section_without_saved_notes(self):
        memory = Mock()
        memory.recall_for_prompt.return_value = None
        service = ChatService(
            self.client, self.store, max_history_messages=20, memory=memory
        )
        self.client.chat_stream.return_value = FakeStream([ChatEvent(content="OK", done=True)])
        list(service.stream_reply(self.conversation.id, "Hello", "model"))
        system = self.client.chat_stream.call_args.args[1][0].content
        self.assertNotIn("HLNA memory", system)

    def test_unknown_skill_is_rejected_before_persisting_the_user_message(self):
        with self.assertRaisesRegex(ValueError, "unknown skill_id"):
            list(self.service.stream_reply(
                self.conversation.id, "Question", "model",
                skill_ids=("external-code",),
            ))
        self.assertEqual(self.store.get_messages(self.conversation.id), ())
        self.client.chat_stream.assert_not_called()


if __name__ == "__main__":
    unittest.main()
