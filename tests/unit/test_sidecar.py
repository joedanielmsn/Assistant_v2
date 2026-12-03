from __future__ import annotations

import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock

from hlna.app.host import HostConfig, HostRuntime
from hlna.app.ipc import IpcCommandRouter, MAX_REQUEST_BYTES
from hlna.app.sidecar import PROTOCOL_VERSION, run_sidecar


class SidecarEntryPointTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.host = HostRuntime(HostConfig(Path(self.temp.name)), client=Mock())
        self.stderr = io.StringIO()

    def tearDown(self):
        if not self.host._resources_closed:
            self.host.close()
        self.temp.cleanup()

    def _factory(self, data_dir, settings_path):
        resolved = Path(self.temp.name).resolve()
        self.assertEqual(Path(data_dir), resolved)
        self.assertEqual(Path(settings_path), resolved / "settings.json")
        return self.host

    def _request(self, command, payload):
        return json.dumps({
            "contract_version": 1,
            "request_id": "sidecar-test",
            "command": command,
            "payload": payload,
        }).encode("utf-8") + b"\n"

    def test_handshake_request_response_and_eof_shutdown(self):
        source = self._request("calculator.evaluate", {"expression": "7 * 6"})
        stdout = io.BytesIO()
        code = run_sidecar(
            self.temp.name, io.BytesIO(source), stdout, self.stderr,
            host_factory=self._factory,
        )
        self.assertEqual(code, 0)
        lines = stdout.getvalue().splitlines()
        self.assertEqual(json.loads(lines[0]), {
            "kind": "ready", "protocol_version": PROTOCOL_VERSION,
        })
        response = json.loads(lines[1])
        self.assertTrue(response["ok"])
        self.assertEqual(response["result"]["value"], 42)
        self.assertTrue(self.host._resources_closed)
        self.assertEqual(self.stderr.getvalue(), "")

    def test_oversized_frame_is_drained_and_next_request_is_served(self):
        valid = self._request("calculator.evaluate", {"expression": "2 + 2"})
        source = b"x" * (MAX_REQUEST_BYTES + 1) + b"\n" + valid
        stdout = io.BytesIO()
        code = run_sidecar(
            self.temp.name, io.BytesIO(source), stdout, self.stderr,
            host_factory=self._factory,
        )
        self.assertEqual(code, 0)
        lines = stdout.getvalue().splitlines()
        self.assertEqual(len(lines), 3)
        self.assertEqual(json.loads(lines[1])["error"]["code"], "request_too_large")
        self.assertEqual(json.loads(lines[2])["result"]["value"], 4)

    def test_malformed_json_does_not_terminate_the_sidecar(self):
        source = b"{not-json}\n" + self._request("calculator.evaluate", {"expression": "3 + 3"})
        stdout = io.BytesIO()
        code = run_sidecar(
            self.temp.name, io.BytesIO(source), stdout, self.stderr,
            host_factory=self._factory,
        )
        self.assertEqual(code, 0)
        lines = stdout.getvalue().splitlines()
        self.assertFalse(json.loads(lines[1])["ok"])
        self.assertEqual(json.loads(lines[2])["result"]["value"], 6)

    def test_router_rejects_oversized_responses(self):
        class LargeHost:
            def list_conversations(self, *, limit=50):
                from hlna.storage import Conversation
                return tuple(
                    Conversation(str(i), "x" * 3000, "timestamp", "timestamp")
                    for i in range(limit)
                )

        router = IpcCommandRouter(LargeHost())
        response = router.dispatch_json(json.dumps({
            "contract_version": 1,
            "request_id": "large",
            "command": "conversations.list",
            "payload": {"limit": 500},
        }))
        self.assertEqual(json.loads(response)["error"]["code"], "response_too_large")


if __name__ == "__main__":
    unittest.main()
