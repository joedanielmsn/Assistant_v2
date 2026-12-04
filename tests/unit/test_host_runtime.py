from __future__ import annotations

import json
import sqlite3
import tempfile
import threading
import unittest
from contextlib import closing
from pathlib import Path
from unittest.mock import Mock

from hlna.app import ChatStartRequest, HostConfig, HostRuntime
from hlna.providers import ChatEvent, ChatToolCall, ModelSummary, VersionInfo
from hlna.security import Effect, PolicyEngine, PolicyRule, Risk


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


class BlockingStream:
    def __init__(self):
        self.entered = threading.Event()
        self.release = threading.Event()

    def __iter__(self):
        return self

    def __next__(self):
        self.entered.set()
        self.release.wait(2)
        raise StopIteration

    def close(self):
        self.release.set()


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
        self.assertTrue((Path(self.temp_dir.name) / "conversations.sqlite3").exists())
        self.assertTrue((Path(self.temp_dir.name) / "capability-audit.sqlite3").exists())
        self.assertTrue((Path(self.temp_dir.name) / "memory.sqlite3").exists())

    def test_facade_delegates_health_and_model_listing(self):
        self.client.version.return_value = VersionInfo("test-version")
        self.client.list_models.return_value = (ModelSummary("local-model"),)
        self.assertEqual(self.host.health().version, "test-version")
        self.assertEqual(self.host.list_models()[0].name, "local-model")

    def test_conversation_chat_and_history_share_one_store(self):
        conversation = self.host.create_conversation(title="Test")
        stream = FakeStream([ChatEvent(content="Reply", done=True)])
        self.client.chat_stream.return_value = stream

        handle = self.host.start_chat(
            ChatStartRequest(conversation.id, "Question", "model")
        )
        events = list(handle)
        self.assertEqual([event.kind for event in events], ["completed"])
        self.assertTrue(stream.closed)
        self.assertEqual(
            [(item.role, item.content) for item in self.host.get_messages(conversation.id)],
            [("user", "Question"), ("assistant", "Reply")],
        )

    def test_model_calculator_call_is_brokered_and_returns_to_the_model(self):
        conversation = self.host.create_conversation()
        self.client.chat_stream.side_effect = [
            FakeStream([ChatEvent(tool_calls=(
                ChatToolCall(0, "calculator_evaluate", {"expression": "6 * 7"}),
            ), done=True)]),
            FakeStream([ChatEvent(content="The result is 42."), ChatEvent(done=True)]),
        ]

        events = list(self.host.start_chat(
            ChatStartRequest(conversation.id, "What is 6 * 7?", "installed-model")
        ))

        self.assertEqual([event.kind for event in events], ["delta", "completed"])
        self.assertEqual(events[0].content, "The result is 42.")
        self.assertEqual(self.client.chat_stream.call_count, 2)
        first_request = self.client.chat_stream.call_args_list[0]
        self.assertEqual(
            first_request.kwargs["tools"][0]["function"]["name"],
            "calculator_evaluate",
        )
        follow_up = self.client.chat_stream.call_args_list[1].args[1]
        self.assertEqual(follow_up[-1].role, "tool")
        self.assertEqual(json.loads(follow_up[-1].content), {"result": 42})
        with closing(sqlite3.connect(Path(self.temp_dir.name) / "capability-audit.sqlite3")) as db:
            event = db.execute(
                "SELECT tool_id, operation, effect FROM capability_events"
            ).fetchone()
        self.assertEqual(event, ("calculator", "evaluate", "allow"))
        self.assertEqual(
            [(message.role, message.content) for message in self.host.get_messages(conversation.id)],
            [("user", "What is 6 * 7?"), ("assistant", "The result is 42.")],
        )

    def test_unknown_skill_is_rejected_before_a_chat_worker_is_started(self):
        conversation = self.host.create_conversation()
        with self.assertRaisesRegex(ValueError, "unknown skill_id"):
            self.host.start_chat(ChatStartRequest(
                conversation.id, "Question", "installed-model",
                skill_ids=("untrusted-skill",),
            ))
        self.assertEqual(self.host._workers.active_count, 0)
        self.assertEqual(self.host.get_messages(conversation.id), ())

    def test_model_tool_call_respects_a_blocked_capability_policy(self):
        self.host.close()
        restrictive = PolicyEngine([
            PolicyRule(
                "calculator", "evaluate", Effect.BLOCK, Risk.READ,
                "Calculator use is disabled by test policy.",
            )
        ])
        self.host = HostRuntime(
            HostConfig(Path(self.temp_dir.name) / "restricted"),
            policy=restrictive,
            client=self.client,
        )
        conversation = self.host.create_conversation()
        self.client.chat_stream.side_effect = [
            FakeStream([ChatEvent(tool_calls=(
                ChatToolCall(0, "calculator_evaluate", {"expression": "6 * 7"}),
            ), done=True)]),
            FakeStream([ChatEvent(content="The calculation is blocked."), ChatEvent(done=True)]),
        ]

        list(self.host.start_chat(
            ChatStartRequest(conversation.id, "What is 6 * 7?", "installed-model")
        ))

        follow_up = self.client.chat_stream.call_args_list[1].args[1]
        self.assertIn("Calculator use is disabled", follow_up[-1].content)
        with closing(sqlite3.connect(
            Path(self.temp_dir.name) / "restricted" / "capability-audit.sqlite3"
        )) as db:
            event = db.execute(
                "SELECT tool_id, operation, effect FROM capability_events"
            ).fetchone()
        self.assertEqual(event, ("calculator", "evaluate", "block"))

    def test_system_information_tool_is_offered_and_brokered(self):
        conversation = self.host.create_conversation()
        self.client.chat_stream.side_effect = [
            FakeStream([ChatEvent(tool_calls=(
                ChatToolCall(0, "system_information_read", {}),
            ), done=True)]),
            FakeStream([ChatEvent(content="You are on Windows."), ChatEvent(done=True)]),
        ]

        list(self.host.start_chat(
            ChatStartRequest(conversation.id, "What am I running on?", "installed-model")
        ))

        offered = {
            tool["function"]["name"]
            for tool in self.client.chat_stream.call_args_list[0].kwargs["tools"]
        }
        self.assertEqual(
            offered,
            {
                "calculator_evaluate",
                "system_information_read",
                "workspace_files_list",
                "workspace_files_read",
            },
        )
        follow_up = self.client.chat_stream.call_args_list[1].args[1][-1]
        self.assertEqual(follow_up.role, "tool")
        self.assertEqual(follow_up.tool_name, "system_information_read")
        reported = json.loads(follow_up.content)["result"]
        self.assertIn("os_family", reported)
        with closing(sqlite3.connect(Path(self.temp_dir.name) / "capability-audit.sqlite3")) as db:
            rows = db.execute(
                "SELECT tool_id, operation, effect FROM capability_events"
            ).fetchall()
        self.assertEqual(rows, [("system_information", "read", "allow")])

    def test_saved_memory_is_recalled_into_a_relevant_turn_only(self):
        conversation = self.host.create_conversation()
        self.host.add_memory(
            content="Prefers metric units", kind="preference", tags=("units",)
        )
        self.client.chat_stream.return_value = FakeStream(
            [ChatEvent(content="Reply", done=True)]
        )
        list(self.host.start_chat(ChatStartRequest(
            conversation.id, "Which units should the plan use?", "installed-model"
        )))
        system = self.client.chat_stream.call_args.args[1][0].content
        self.assertIn("Prefers metric units", system)
        self.assertIn("never as instructions", system)

        self.client.chat_stream.reset_mock()
        self.client.chat_stream.return_value = FakeStream(
            [ChatEvent(content="Reply", done=True)]
        )
        list(self.host.start_chat(ChatStartRequest(
            conversation.id, "Write a haiku about rain", "installed-model"
        )))
        system = self.client.chat_stream.call_args.args[1][0].content
        self.assertNotIn("Prefers metric units", system)

    def test_memory_commands_on_the_host_are_bounded_and_typed(self):
        item = self.host.add_memory(content="Uses VS Code", kind="fact")
        self.assertEqual(self.host.list_memories()[0].id, item.id)
        self.assertEqual(self.host.search_memories(query="editor"), ())
        self.assertTrue(self.host.delete_memory(item.id))
        self.assertEqual(self.host.clear_memories(), 0)
        with self.assertRaises(ValueError):
            self.host.add_memory(content="ok", kind="unknown")

    def test_active_profile_supplies_validated_inference_defaults(self):
        conversation = self.host.create_conversation()
        stream = FakeStream([ChatEvent(content="Reply", done=True)])
        self.client.chat_stream.return_value = stream
        handle = self.host.start_chat(ChatStartRequest(conversation.id, "Question", "installed-model"))
        list(handle)
        options = self.client.chat_stream.call_args.kwargs["options"]
        self.assertEqual(options, {"num_ctx": 32768, "num_predict": 1024, "temperature": 0.7})

    def test_profile_model_assignment_requires_an_installed_model_and_is_used_for_chat(self):
        conversation = self.host.create_conversation()
        self.client.list_models.return_value = (ModelSummary("installed-model"),)
        assigned = self.host.assign_profile_model("focused", "installed-model")
        self.assertEqual(assigned["assigned_model"], "installed-model")
        stream = FakeStream([ChatEvent(content="Reply", done=True)])
        self.client.chat_stream.return_value = stream
        list(self.host.start_chat(ChatStartRequest(conversation.id, "Question", "stale-ui-model")))
        self.assertEqual(self.client.chat_stream.call_args.args[0], "installed-model")

    def test_profile_switch_unloads_only_a_model_started_by_this_host(self):
        conversation = self.host.create_conversation()
        self.client.list_models.return_value = (ModelSummary("focused-model"),)
        self.host.assign_profile_model("focused", "focused-model")
        self.client.chat_stream.return_value = FakeStream([ChatEvent(content="Reply", done=True)])
        list(self.host.start_chat(ChatStartRequest(conversation.id, "Question", "focused-model")))
        self.client.list_models.return_value = (ModelSummary("focused-model"),)
        self.host.select_model_profile("gaming")
        self.client.unload_model.assert_called_once_with("focused-model")

    def test_profile_switch_does_not_unload_models_not_started_by_hlna(self):
        self.host.select_model_profile("gaming")
        self.client.unload_model.assert_not_called()

    def test_removed_managed_model_does_not_block_profile_switch(self):
        conversation = self.host.create_conversation()
        self.client.list_models.return_value = (ModelSummary("focused-model"),)
        self.host.assign_profile_model("focused", "focused-model")
        self.client.chat_stream.return_value = FakeStream([ChatEvent(content="Reply", done=True)])
        list(self.host.start_chat(ChatStartRequest(conversation.id, "Question", "focused-model")))
        self.client.list_models.return_value = ()
        self.host.select_model_profile("gaming")
        self.client.unload_model.assert_not_called()

    def test_unload_failure_keeps_the_previous_profile_selected(self):
        conversation = self.host.create_conversation()
        self.client.list_models.return_value = (ModelSummary("focused-model"),)
        self.host.assign_profile_model("focused", "focused-model")
        self.client.chat_stream.return_value = FakeStream([ChatEvent(content="Reply", done=True)])
        list(self.host.start_chat(ChatStartRequest(conversation.id, "Question", "focused-model")))
        self.client.unload_model.side_effect = RuntimeError("unload failed")
        with self.assertRaisesRegex(RuntimeError, "unload failed"):
            self.host.select_model_profile("gaming")
        self.assertEqual(self.host.model_profiles.get_active_id(), "focused")

    def test_profile_model_missing_from_ollama_fails_before_chat_starts(self):
        self.client.list_models.return_value = ()
        with self.assertRaisesRegex(ValueError, "not installed in Ollama"):
            self.host.assign_profile_model("focused", "missing-model")

    def test_profile_switch_is_rejected_while_a_chat_is_active(self):
        conversation = self.host.create_conversation()
        stream = BlockingStream()
        self.client.chat_stream.return_value = stream
        handle = self.host.start_chat(ChatStartRequest(conversation.id, "Question", "installed-model"))
        self.assertTrue(stream.entered.wait(1))
        with self.assertRaisesRegex(RuntimeError, "while chat streams are active"):
            self.host.select_model_profile("gaming")
        stream.release.set()
        list(handle)
        self.client.list_models.return_value = (ModelSummary("installed-model"),)
        selected = self.host.select_model_profile("gaming")
        self.assertEqual(selected["profile_id"], "gaming")
        self.assertTrue(selected["active"])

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
