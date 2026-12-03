from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock

from hlna.app.config import HostConfigError, HostConfigStore
from hlna.app.host import HostConfig


class HostConfigStoreTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path = Path(self.temp.name) / "settings.json"
        self.store = HostConfigStore(self.path)
        self.defaults = HostConfig(Path(self.temp.name) / "data")

    def tearDown(self):
        self.temp.cleanup()

    def test_missing_file_is_initialized_with_defaults(self):
        loaded = self.store.load(self.defaults)
        self.assertEqual(loaded, self.defaults)
        self.assertEqual(json.loads(self.path.read_text())["schema_version"], 1)

    def test_round_trip_persists_preferences_not_data_directory(self):
        config = HostConfig(
            self.defaults.data_dir, provider_timeout=42.5,
            max_history_messages=250, max_concurrent_chats=3,
            stream_queue_capacity=128,
        )
        self.store.save(config)
        loaded = self.store.load(HostConfig(Path(self.temp.name) / "new-data"))
        self.assertEqual(loaded.data_dir, Path(self.temp.name) / "new-data")
        self.assertEqual(loaded.provider_timeout, 42.5)
        self.assertEqual(loaded.max_history_messages, 250)
        self.assertEqual(loaded.max_concurrent_chats, 3)
        self.assertEqual(loaded.stream_queue_capacity, 128)

    def test_v0_document_is_migrated_and_written_as_v1(self):
        self.path.write_text(json.dumps({
            "schema_version": 0, "provider_timeout": 45,
            "max_history_messages": 200,
        }))
        loaded = self.store.load(self.defaults)
        self.assertEqual(loaded.provider_timeout, 45)
        self.assertEqual(loaded.max_history_messages, 200)
        self.assertEqual(json.loads(self.path.read_text())["schema_version"], 1)

    def test_unknown_fields_are_rejected_instead_of_silently_ignored(self):
        self.store.save(self.defaults)
        document = json.loads(self.path.read_text())
        document["api_key"] = "must-not-be-stored"
        self.path.write_text(json.dumps(document))
        with self.assertRaises(HostConfigError):
            self.store.load(self.defaults)

    def test_remote_urls_and_invalid_ranges_are_rejected(self):
        self.store.save(self.defaults)
        document = json.loads(self.path.read_text())
        document["ollama_base_url"] = "https://example.com"
        self.path.write_text(json.dumps(document))
        with self.assertRaises(HostConfigError):
            self.store.load(self.defaults)
        document["ollama_base_url"] = "http://127.0.0.1:11434"
        document["max_concurrent_chats"] = True
        self.path.write_text(json.dumps(document))
        with self.assertRaises(HostConfigError):
            self.store.load(self.defaults)

    def test_non_finite_numeric_values_are_rejected(self):
        self.path.write_text(
            '{"schema_version":1,"ollama_base_url":"http://127.0.0.1:11434",'
            '"provider_timeout":NaN,"max_history_messages":500,'
            '"max_concurrent_chats":2,"stream_queue_capacity":64,"shutdown_timeout":5}'
        )
        with self.assertRaises(HostConfigError):
            self.store.load(self.defaults)
        with self.assertRaises(ValueError):
            HostConfig(self.defaults.data_dir, provider_timeout=float("inf"))

    def test_duplicate_keys_and_future_schema_are_rejected(self):
        self.path.write_text('{"schema_version":1,"schema_version":1}')
        with self.assertRaises(HostConfigError):
            self.store.load(self.defaults)
        self.path.write_text('{"schema_version":99}')
        with self.assertRaises(HostConfigError):
            self.store.load(self.defaults)

    def test_invalid_legacy_values_are_not_written_as_a_migration(self):
        self.path.write_text('{"schema_version":0,"max_history_messages":0}')
        with self.assertRaises(HostConfigError):
            self.store.load(self.defaults)
        self.assertIn('"schema_version":0', self.path.read_text())

    def test_host_runtime_can_boot_from_persisted_settings(self):
        from hlna.app import HostRuntime
        runtime = HostRuntime.from_settings(
            self.defaults.data_dir, self.path, client=Mock(), provider_timeout=44.0
        )
        try:
            self.assertEqual(runtime.config.provider_timeout, 44.0)
            self.assertTrue(self.path.exists())
        finally:
            runtime.close()


if __name__ == "__main__":
    unittest.main()
