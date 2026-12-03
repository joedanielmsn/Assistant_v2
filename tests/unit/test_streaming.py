from __future__ import annotations

import tempfile
import threading
import time
import unittest
from pathlib import Path
from unittest.mock import Mock

from hlna.app import ChatStartRequest, HostConfig, HostRuntime
from hlna.app.streaming import BackgroundChatRunner, ChatStreamCapacityError
from hlna.providers import ChatEvent


class FakeStream:
    def __init__(self, events, *, started=None, release=None):
        self.events = iter(events)
        self.closed = False
        self.started = started
        self.release = release

    def __iter__(self):
        return self

    def __next__(self):
        if self.started is not None:
            self.started.set()
        if self.release is not None:
            self.release.wait(2)
        return next(self.events)

    def close(self):
        self.closed = True


class StreamingContractTests(unittest.TestCase):
    def test_request_snapshots_nested_json_options(self):
        options = {"temperature": 0.2, "nested": {"top_k": 10}}
        request = ChatStartRequest(
            "conversation-1", "Hello", "model",
            skill_ids=["calculation"], options=options,
        )
        options["nested"]["top_k"] = 99
        self.assertEqual(request.to_dict()["options"]["nested"]["top_k"], 10)
        self.assertEqual(request.to_dict()["skill_ids"], ["calculation"])
        with self.assertRaises(TypeError):
            request.options["nested"]["top_k"] = 20

    def test_request_rejects_non_json_and_unsupported_contract(self):
        with self.assertRaises(ValueError):
            ChatStartRequest("c", "hello", "m", options={"bad": object()})
        with self.assertRaises(ValueError):
            ChatStartRequest("c", "hello", "m", contract_version=2)
        with self.assertRaises(ValueError):
            ChatStartRequest("c", "hello", "m", skill_ids=["bad id"])
        with self.assertRaises(ValueError):
            ChatStartRequest("c", "hello", "m", skill_ids=["calculation", "calculation"])


class BackgroundChatRunnerTests(unittest.TestCase):
    def _request(self):
        return ChatStartRequest("conversation-1", "Hello", "model")

    def test_worker_publishes_deltas_then_completion(self):
        runner = BackgroundChatRunner(queue_capacity=2)
        stream = FakeStream([ChatEvent(content="Hi"), ChatEvent(done=True, metadata={"eval_count": 1})])
        handle = runner.submit(self._request().conversation_id, lambda: stream)
        events = list(handle)
        self.assertEqual([event.kind for event in events], ["delta", "completed"])
        self.assertEqual(events[0].content, "Hi")
        self.assertEqual(events[1].metadata["eval_count"], 1)
        self.assertTrue(stream.closed)
        # The terminal event is delivered just before the worker unregisters
        # itself. Wait for that final bookkeeping rather than racing the thread.
        deadline = time.monotonic() + 1
        while runner.active_count and time.monotonic() < deadline:
            time.sleep(0.01)
        self.assertEqual(runner.active_count, 0)
        self.assertTrue(runner.shutdown())

    def test_capacity_is_enforced(self):
        runner = BackgroundChatRunner(max_concurrent=1)
        started = threading.Event()
        release = threading.Event()
        stream = FakeStream([ChatEvent(done=True)], started=started, release=release)
        handle = runner.submit(self._request().conversation_id, lambda: stream)
        self.assertTrue(started.wait(1))
        with self.assertRaises(ChatStreamCapacityError):
            runner.submit(self._request().conversation_id, lambda: FakeStream([]))
        release.set()
        self.assertEqual([event.kind for event in handle], ["completed"])
        self.assertTrue(runner.shutdown())

    def test_bounded_buffer_applies_backpressure(self):
        runner = BackgroundChatRunner(queue_capacity=1)
        second_requested = threading.Event()

        def source():
            yield ChatEvent(content="first")
            second_requested.set()
            yield ChatEvent(content="second")
            yield ChatEvent(done=True)

        handle = runner.submit(self._request().conversation_id, source)
        self.assertTrue(second_requested.wait(1))
        time.sleep(0.03)
        self.assertTrue(handle.is_alive)
        first = handle.get(timeout=1)
        self.assertEqual(first.content, "first")
        events = list(handle)
        self.assertEqual([event.content for event in events if event.kind == "delta"], ["second"])
        self.assertEqual(events[-1].kind, "completed")
        self.assertTrue(runner.shutdown())

    def test_cancel_is_cooperative_and_emits_terminal_event(self):
        runner = BackgroundChatRunner()
        started = threading.Event()
        release = threading.Event()
        stream = FakeStream([ChatEvent(content="late"), ChatEvent(done=True)], started=started, release=release)
        handle = runner.submit(self._request().conversation_id, lambda: stream)
        self.assertTrue(started.wait(1))
        handle.cancel()
        release.set()
        events = list(handle)
        self.assertEqual(events[-1].kind, "cancelled")
        self.assertTrue(stream.closed)
        self.assertTrue(runner.shutdown())

    def test_shutdown_reports_worker_that_is_still_blocked(self):
        runner = BackgroundChatRunner()
        started = threading.Event()
        release = threading.Event()
        stream = FakeStream([ChatEvent(done=True)], started=started, release=release)
        handle = runner.submit(self._request().conversation_id, lambda: stream)
        self.assertTrue(started.wait(1))
        self.assertFalse(runner.shutdown(wait_timeout=0))
        release.set()
        self.assertEqual([event.kind for event in handle], ["cancelled"])
        deadline = time.monotonic() + 1
        while runner.active_count and time.monotonic() < deadline:
            time.sleep(0.01)
        self.assertEqual(runner.active_count, 0)


class HostBackgroundIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.client = Mock()
        self.host = HostRuntime(
            HostConfig(Path(self.temp_dir.name), shutdown_timeout=0.05),
            client=self.client,
        )
        self.conversation = self.host.create_conversation()

    def tearDown(self):
        self.host.close()
        self.temp_dir.cleanup()

    def test_host_exposes_background_stream_contract(self):
        self.client.chat_stream.return_value = FakeStream([
            ChatEvent(content="Background "),
            ChatEvent(content="reply"),
            ChatEvent(done=True),
        ])
        handle = self.host.start_chat(
            ChatStartRequest(self.conversation.id, "Question", "model")
        )
        events = list(handle)
        self.assertEqual([event.kind for event in events], ["delta", "delta", "completed"])
        self.assertEqual(
            [(m.role, m.content) for m in self.host.get_messages(self.conversation.id)],
            [("user", "Question"), ("assistant", "Background reply")],
        )

    def test_host_cancel_and_deferred_resource_cleanup(self):
        started = threading.Event()
        release = threading.Event()
        stream = FakeStream([ChatEvent(done=True)], started=started, release=release)
        self.client.chat_stream.return_value = stream
        handle = self.host.start_chat(
            ChatStartRequest(self.conversation.id, "Question", "model")
        )
        self.assertTrue(started.wait(1))
        self.assertTrue(self.host.cancel_chat(handle.stream_id))
        self.assertFalse(self.host.close())
        self.assertFalse(self.host._resources_closed)
        release.set()
        self.assertEqual([event.kind for event in handle], ["cancelled"])
        deadline = time.monotonic() + 1
        while not self.host._resources_closed and time.monotonic() < deadline:
            time.sleep(0.01)
        self.assertTrue(self.host._resources_closed)

    def test_host_rejects_new_streams_after_close(self):
        self.host.close()
        with self.assertRaisesRegex(RuntimeError, "host is closed"):
            self.host.start_chat(
                ChatStartRequest(self.conversation.id, "Question", "model")
            )


if __name__ == "__main__":
    unittest.main()
