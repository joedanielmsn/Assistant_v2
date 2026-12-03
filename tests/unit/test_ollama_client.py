from __future__ import annotations

import json
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from hlna.providers import (
    ChatMessage,
    ChatToolCall,
    OllamaClient,
    OllamaProtocolError,
    OllamaServiceError,
)


class _Handler(BaseHTTPRequestHandler):
    chat_payload: dict | None = None
    malformed_stream = False
    fail_chat = False
    chat_records: list[bytes] | None = None

    def log_message(self, *_: object) -> None:
        pass

    def do_GET(self) -> None:
        if self.path == "/api/version":
            body = b'{"version":"0.14.0"}'
        elif self.path == "/api/tags":
            body = b'{"models":[{"name":"qwen3:latest","size":123,"digest":"abc"}]}'
        else:
            self.send_error(404)
            return
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self) -> None:
        length = int(self.headers.get("Content-Length", "0"))
        payload = json.loads(self.rfile.read(length))
        if self.path == "/api/generate":
            type(self).generate_payload = payload
            body = b'{"done":true,"response":""}'
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        if self.path != "/api/chat":
            self.send_error(404)
            return
        type(self).chat_payload = payload
        if type(self).fail_chat:
            body = b'{"error":"model not found"}'
            self.send_response(404)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        if type(self).malformed_stream:
            body = b'not-json\n'
            self.send_response(200)
            self.send_header("Content-Type", "application/x-ndjson")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        records = type(self).chat_records or [
            b'{"message":{"role":"assistant","content":"Hel"}}\n',
            b'{"message":{"role":"assistant","content":"lo"},"done":false}\n',
            b'{"message":{"role":"assistant","content":""},"done":true,"done_reason":"stop","eval_count":2}\n',
        ]
        body = b"".join(records)
        self.send_response(200)
        self.send_header("Content-Type", "application/x-ndjson")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        # Deliberately split writes: the client must parse by line, not socket chunk.
        try:
            for part in (body[:17], body[17:43], body[43:]):
                self.wfile.write(part)
                self.wfile.flush()
        except (BrokenPipeError, ConnectionAbortedError, ConnectionResetError):
            # Early client close is an intentional behavior under test.
            pass


class OllamaClientTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), _Handler)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.base_url = f"http://127.0.0.1:{cls.server.server_port}"

    @classmethod
    def tearDownClass(cls) -> None:
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=2)

    def setUp(self) -> None:
        _Handler.chat_payload = None
        _Handler.malformed_stream = False
        _Handler.fail_chat = False
        _Handler.chat_records = None
        self.client = OllamaClient(self.base_url)

    def test_loopback_health_and_model_listing(self) -> None:
        self.assertEqual(self.client.version().version, "0.14.0")
        models = self.client.list_models()
        self.assertEqual(len(models), 1)
        self.assertEqual(models[0].name, "qwen3:latest")
        self.assertEqual(models[0].size, 123)

    def test_unload_model_uses_explicit_zero_keep_alive(self) -> None:
        self.client.unload_model("qwen3:latest")
        self.assertEqual(_Handler.generate_payload, {
            "model": "qwen3:latest", "prompt": "", "stream": False, "keep_alive": 0,
        })

    def test_unload_rejects_invalid_model_names(self) -> None:
        for name in ("", "bad" + chr(10) + "model", "x" * 257):
            with self.subTest(name=name), self.assertRaises(ValueError):
                self.client.unload_model(name)

    def test_chat_stream_parses_records_and_sends_explicit_history(self) -> None:
        messages = [
            ChatMessage("system", "Be concise."),
            ChatMessage("user", "Hello"),
        ]
        with self.client.chat_stream(
            "qwen3:latest", messages, options={"temperature": 0.2}
        ) as stream:
            events = list(stream)
        self.assertEqual([event.content for event in events], ["Hel", "lo", ""])
        self.assertTrue(events[-1].done)
        self.assertEqual(events[-1].done_reason, "stop")
        self.assertEqual(events[-1].metadata["eval_count"], 2)
        self.assertEqual(_Handler.chat_payload["model"], "qwen3:latest")
        self.assertEqual(_Handler.chat_payload["stream"], True)
        self.assertIs(_Handler.chat_payload["think"], False)
        self.assertEqual(
            _Handler.chat_payload["messages"],
            [
                {"role": "system", "content": "Be concise."},
                {"role": "user", "content": "Hello"},
            ],
        )

    def test_chat_stream_can_explicitly_enable_thinking(self) -> None:
        with self.client.chat_stream(
            "qwen3:latest", [ChatMessage("user", "Hello")], think=True
        ) as stream:
            list(stream)
        self.assertIs(_Handler.chat_payload["think"], True)

    def test_chat_stream_round_trips_tool_calls_and_results(self) -> None:
        _Handler.chat_records = [
            b'{"message":{"role":"assistant","content":"","tool_calls":[{"type":"function","function":{"index":0,"name":"calculator_evaluate","arguments":{"expression":"6 * 7"}}}]},"done":true}\n',
        ]
        tool = {
            "type": "function",
            "function": {
                "name": "calculator_evaluate",
                "parameters": {"type": "object"},
            },
        }
        call = ChatToolCall(0, "calculator_evaluate", {"expression": "6 * 7"})
        messages = [
            ChatMessage("user", "Calculate 6 * 7"),
            ChatMessage("assistant", "", tool_calls=(call,)),
            ChatMessage("tool", '{"result":42}', tool_name="calculator_evaluate"),
        ]
        with self.client.chat_stream(
            "qwen3:latest", messages, tools=[tool]
        ) as stream:
            events = list(stream)

        self.assertEqual(events[0].tool_calls, (call,))
        self.assertEqual(_Handler.chat_payload["tools"], [tool])
        self.assertEqual(
            _Handler.chat_payload["messages"][1]["tool_calls"][0]["function"],
            {
                "index": 0,
                "name": "calculator_evaluate",
                "arguments": {"expression": "6 * 7"},
            },
        )
        self.assertEqual(
            _Handler.chat_payload["messages"][2],
            {
                "role": "tool",
                "content": '{"result":42}',
                "tool_name": "calculator_evaluate",
            },
        )

    def test_malformed_ndjson_fails_as_protocol_error(self) -> None:
        _Handler.malformed_stream = True
        with self.assertRaises(OllamaProtocolError):
            next(self.client.chat_stream("qwen3:latest", [ChatMessage("user", "Hi")]))

    def test_http_error_is_reported_without_leaking_raw_request(self) -> None:
        _Handler.fail_chat = True
        with self.assertRaisesRegex(OllamaServiceError, "HTTP 404"):
            self.client.chat_stream("missing:model", [ChatMessage("user", "Hi")])

    def test_stream_can_be_closed_early(self) -> None:
        stream = self.client.chat_stream("qwen3:latest", [ChatMessage("user", "Hi")])
        stream.close()
        with self.assertRaises(StopIteration):
            next(stream)

    def test_remote_hosts_are_rejected_by_default(self) -> None:
        with self.assertRaisesRegex(ValueError, "remote Ollama hosts"):
            OllamaClient("http://192.0.2.10:11434")

    def test_invalid_message_role_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            ChatMessage("tool", "run something")


if __name__ == "__main__":
    unittest.main()
