from __future__ import annotations

import json
import tempfile
import threading
import unittest
from pathlib import Path
from unittest.mock import Mock

from hlna.app import HostConfig, HostRuntime
from hlna.app.ipc import IpcCommandRouter
from hlna.providers import ChatEvent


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


class SlowStream:
    def __init__(self):
        self.release = threading.Event()

    def __iter__(self):
        return self

    def __next__(self):
        self.release.wait(0.2)
        return ChatEvent(done=True)

    def close(self):
        self.release.set()


class IpcCommandRouterTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.client = Mock()
        self.host = HostRuntime(HostConfig(Path(self.temp.name)), client=self.client)
        self.router = IpcCommandRouter(self.host)
        self.conversation = self.host.create_conversation()

    def tearDown(self):
        self.host.close()
        self.temp.cleanup()

    def request(self, command, payload=None, **overrides):
        value = {
            "contract_version": 1, "request_id": "test-request",
            "command": command, "payload": payload or {},
        }
        value.update(overrides)
        return json.dumps(value)

    def call(self, command, payload=None):
        return json.loads(self.router.dispatch_json(self.request(command, payload)))

    def test_allowlisted_calculator_and_conversation_commands(self):
        result = self.call("calculator.evaluate", {"expression": "(4 + 2) * 3"})
        self.assertTrue(result["ok"])
        self.assertEqual(result["result"]["value"], 18)
        listed = self.call("conversations.list")
        self.assertEqual(listed["result"][0]["id"], self.conversation.id)

    def test_skill_catalog_is_allowlisted_and_exposes_provenance(self):
        result = self.call("skills.list")
        self.assertTrue(result["ok"])
        self.assertEqual(len(result["result"]), 1)
        skill = result["result"][0]
        self.assertEqual(skill["skill_id"], "calculation")
        self.assertEqual(skill["source"], "HLNA built-in")
        self.assertEqual(skill["version"], 1)
        self.assertEqual(skill["tool_ids"], ["calculator_evaluate"])
        self.assertNotIn("instructions", skill)

    def test_skill_search_uses_local_metadata_and_never_returns_instructions(self):
        result = self.call("skills.search", {"query": "calculator"})
        self.assertTrue(result["ok"])
        self.assertEqual([skill["skill_id"] for skill in result["result"]], ["calculation"])
        self.assertNotIn("instructions", result["result"][0])

        missing = self.call("skills.search", {"query": "weather"})
        self.assertTrue(missing["ok"])
        self.assertEqual(missing["result"], [])

        invalid = self.call("skills.search", {"query": "x" * 513})
        self.assertFalse(invalid["ok"])

    def test_chat_stream_is_started_and_events_are_polled(self):
        stream = FakeStream([ChatEvent(content="hello"), ChatEvent(done=True)])
        self.client.chat_stream.return_value = stream
        started = self.call("chat.start", {
            "conversation_id": self.conversation.id,
            "content": "Question", "model": "local-model",
        })
        self.assertTrue(started["ok"])
        stream_id = started["result"]["stream_id"]
        delta = self.call("chat.next_event", {"stream_id": stream_id, "timeout": 1})
        done = self.call("chat.next_event", {"stream_id": stream_id, "timeout": 1})
        self.assertEqual(delta["result"]["kind"], "delta")
        self.assertEqual(delta["result"]["content"], "hello")
        self.assertEqual(done["result"]["kind"], "completed")
        self.assertTrue(stream.closed)

    def test_profile_commands_and_inference_validation_are_host_owned(self):
        listed = self.call("profiles.list")
        self.assertTrue(listed["ok"])
        self.assertEqual(listed["result"][0]["profile_id"], "focused")
        selected = self.call("profiles.select", {"profile_id": "gaming"})
        self.assertTrue(selected["ok"])
        self.assertEqual(selected["result"]["profile_id"], "gaming")
        self.client.list_models.return_value = ()
        unavailable = self.call("profiles.assign_model", {
            "profile_id": "gaming", "model_name": "missing-model",
        })
        self.assertFalse(unavailable["ok"])
        invalid = self.call("chat.start", {
            "conversation_id": self.conversation.id,
            "content": "Question", "model": "local-model",
            "options": {"num_ctx": 1024},
        })
        self.assertFalse(invalid["ok"])

    def test_workspace_grants_are_user_controlled_and_persisted(self):
        folder = Path(self.temp.name) / "project"
        folder.mkdir()
        added = self.call("workspace.add", {"path": str(folder)})
        self.assertTrue(added["ok"])
        root_id = added["result"]["id"]
        self.assertEqual(added["result"]["label"], "project")
        self.assertEqual([item["id"] for item in self.call("workspace.list")["result"]], [root_id])

        self.assertFalse(self.call("workspace.add", {"path": "relative/folder"})["ok"])
        self.assertFalse(self.call("workspace.add", {"path": str(folder / "missing")})["ok"])
        self.assertFalse(self.call("workspace.add", {})["ok"])

        removed = self.call("workspace.remove", {"root_id": root_id})
        self.assertEqual(removed["result"], {"removed": True})
        self.assertEqual(self.call("workspace.list")["result"], [])

    def test_permissions_and_activity_are_read_only_host_views(self):
        capabilities = self.call("permissions.list")
        self.assertTrue(capabilities["ok"])
        by_id = {item["tool_id"]: item for item in capabilities["result"]}
        self.assertEqual(set(by_id), {"calculator", "system_information", "workspace_files"})
        operations = {(item["tool_id"], item["operation"]) for item in capabilities["result"]}
        self.assertIn(("workspace_files", "list"), operations)
        self.assertIn(("workspace_files", "read"), operations)
        self.assertEqual(by_id["system_information"]["arguments"], [])
        self.assertEqual(by_id["system_information"]["effect"], "allow")
        self.assertTrue(by_id["calculator"]["reason"])
        self.assertNotIn("run", by_id["calculator"])

        self.call("calculator.evaluate", {"expression": "1 + 1"})
        activity = self.call("activity.list", {"limit": 10})
        self.assertTrue(activity["ok"])
        entry = activity["result"][0]
        self.assertEqual(
            (entry["tool_id"], entry["operation"], entry["effect"]),
            ("calculator", "evaluate", "allow"),
        )
        self.assertNotIn("fingerprint", entry)
        self.assertNotIn("arguments", entry)
        self.assertNotIn("request_id", entry)

        self.assertFalse(self.call("activity.list", {"limit": 0})["ok"])
        self.assertFalse(self.call("activity.list", {"limit": 201})["ok"])

    def test_memory_commands_are_user_owned_typed_and_deletable(self):
        added = self.call("memory.add", {
            "content": "Prefers metric units", "kind": "preference", "tags": ["units"],
        })
        self.assertTrue(added["ok"])
        memory_id = added["result"]["id"]
        self.assertEqual(added["result"]["source"], "user")
        self.assertEqual(added["result"]["tags"], ["units"])

        listed = self.call("memory.list")
        self.assertEqual([item["id"] for item in listed["result"]], [memory_id])
        found = self.call("memory.search", {"query": "which units"})
        self.assertEqual([item["id"] for item in found["result"]], [memory_id])

        updated = self.call("memory.update", {
            "memory_id": memory_id, "content": "Prefers metric units and 24h time",
        })
        self.assertTrue(updated["ok"])
        self.assertIn("24h time", updated["result"]["content"])

        deleted = self.call("memory.delete", {"memory_id": memory_id})
        self.assertEqual(deleted["result"], {"deleted": True})
        self.assertEqual(self.call("memory.list")["result"], [])

    def test_memory_commands_reject_invalid_input(self):
        self.assertFalse(self.call("memory.add", {"content": "   "})["ok"])
        self.assertFalse(self.call("memory.add", {"content": "ok", "kind": "secret"})["ok"])
        self.assertFalse(self.call("memory.add", {"content": "ok", "tags": "not-a-list"})["ok"])
        self.assertFalse(self.call("memory.add", {"content": "ok", "tags": ["a"] * 9})["ok"])
        self.assertFalse(self.call("memory.update", {"memory_id": "missing"})["ok"])
        self.assertFalse(self.call("memory.search", {"query": "x", "limit": 99})["ok"])
        self.assertFalse(self.call("memory.delete", {})["ok"])

    def test_unknown_commands_and_fields_fail_closed(self):
        unknown = self.call("shell.execute", {"command": "whoami"})
        self.assertFalse(unknown["ok"])
        extra = self.call("host.health", {"unexpected": True})
        self.assertFalse(extra["ok"])

    def test_envelope_version_duplicate_keys_and_size_are_checked(self):
        version = json.loads(self.router.dispatch_json(
            self.request("host.health", contract_version=99)
        ))
        self.assertFalse(version["ok"])
        duplicate = self.router.dispatch_json(
            '{"contract_version":1,"request_id":"x","command":"host.health","payload":{},"payload":{}}'
        )
        self.assertFalse(json.loads(duplicate)["ok"])
        oversized = json.loads(self.router.dispatch_json(" " * (1024 * 1024 + 1)))
        self.assertEqual(oversized["error"]["code"], "request_too_large")

    def test_invalid_unicode_text_is_rejected_without_raising(self):
        response = json.loads(self.router.dispatch_json("\ud800"))
        self.assertFalse(response["ok"])
        self.assertEqual(response["error"]["code"], "invalid_request")

    def test_unknown_conversation_and_invalid_expression_return_errors(self):
        missing = self.call("conversations.messages", {"conversation_id": "missing"})
        self.assertFalse(missing["ok"])
        invalid = self.call("calculator.evaluate", {"expression": "__import__('os')"})
        self.assertFalse(invalid["ok"])

    def test_event_timeout_is_a_controlled_response(self):
        self.client.chat_stream.return_value = SlowStream()
        started = self.call("chat.start", {
            "conversation_id": self.conversation.id,
            "content": "Question", "model": "local-model",
        })
        response = self.call("chat.next_event", {
            "stream_id": started["result"]["stream_id"], "timeout": 0,
        })
        self.assertFalse(response["ok"])
        self.assertEqual(response["error"]["code"], "timeout")


if __name__ == "__main__":
    unittest.main()
