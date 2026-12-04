from __future__ import annotations

import json
import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path

from hlna.security import CapabilityBroker, PolicyEngine, SQLiteAuditSink
from hlna.tools import ToolRegistry, workspace_tool_specs
from hlna.workspace import WorkspaceGrants


class WorkspaceToolTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.base = Path(self.temp_dir.name)
        self.folder = self.base / "project"
        (self.folder / "sub").mkdir(parents=True)
        (self.folder / "notes.txt").write_text("hello world", encoding="utf-8")
        (self.folder / "sub" / "inner.txt").write_text("inner", encoding="utf-8")
        (self.folder / ".env").write_text("TOKEN=secret", encoding="utf-8")
        (self.folder / "blob.bin").write_bytes(b"\x00\x01\x02binary")
        (self.folder / "big.txt").write_text("x" * (70 * 1024), encoding="utf-8")

        self.grants = WorkspaceGrants(self.base / "workspace-roots.json")
        self.root = self.grants.add(str(self.folder))
        self.audit_path = self.base / "audit.sqlite3"
        self.audit = SQLiteAuditSink(self.audit_path)
        specs = tuple(workspace_tool_specs(self.grants))
        self.registry = ToolRegistry(
            CapabilityBroker(PolicyEngine([item.policy_rule() for item in specs]), self.audit),
            specs,
        )

    def tearDown(self):
        self.audit.close()
        self.temp_dir.cleanup()

    def invoke(self, name, arguments):
        return json.loads(self.registry.invoke(name, arguments))

    def audit_rows(self):
        with closing(sqlite3.connect(self.audit_path)) as db:
            return db.execute(
                "SELECT tool_id, operation, effect FROM capability_events ORDER BY sequence"
            ).fetchall()

    def test_listing_a_granted_folder_returns_relative_entries(self):
        result = self.invoke(
            "workspace_files_list", {"root_id": self.root.id, "path": ""}
        )
        self.assertEqual(result["result"]["folder"], ".")
        names = {entry["name"]: entry for entry in result["result"]["entries"]}
        self.assertEqual(names["notes.txt"]["kind"], "file")
        self.assertEqual(names["notes.txt"]["size"], 11)
        self.assertEqual(names["sub"]["kind"], "folder")
        self.assertFalse(result["result"]["truncated"])
        self.assertNotIn(str(self.folder), json.dumps(result))

    def test_listing_a_subfolder_and_missing_folder(self):
        result = self.invoke(
            "workspace_files_list", {"root_id": self.root.id, "path": "sub"}
        )
        self.assertEqual([entry["name"] for entry in result["result"]["entries"]], ["inner.txt"])
        missing = self.invoke(
            "workspace_files_list", {"root_id": self.root.id, "path": "nope"}
        )
        self.assertIn("does not exist", missing["error"])

    def test_reading_a_text_file_is_bounded_and_relative(self):
        result = self.invoke(
            "workspace_files_read", {"root_id": self.root.id, "path": "notes.txt"}
        )
        self.assertEqual(result["result"]["content"], "hello world")
        self.assertEqual(result["result"]["file"], "notes.txt")
        self.assertNotIn(str(self.folder), json.dumps(result))

    def test_binary_oversized_and_credential_files_are_refused(self):
        for relative, expected in (
            ("blob.bin", "binary"),
            ("big.txt", "read limit"),
            (".env", "credential-like"),
        ):
            with self.subTest(path=relative):
                result = self.invoke(
                    "workspace_files_read", {"root_id": self.root.id, "path": relative}
                )
                self.assertIn(expected, result["error"])

    def test_paths_outside_the_grant_are_refused_without_echoing_them(self):
        for path in ("../outside.txt", "C:/Windows/win.ini", "/etc/passwd"):
            with self.subTest(path=path):
                result = self.invoke(
                    "workspace_files_read", {"root_id": self.root.id, "path": path}
                )
                self.assertIn("error", result)
                self.assertNotIn("win.ini", result["error"])

    def test_unknown_grant_and_wrong_arguments_fail_closed(self):
        unknown = self.invoke(
            "workspace_files_read", {"root_id": "missing", "path": "notes.txt"}
        )
        self.assertIn("unknown workspace folder", unknown["error"])
        extra = self.invoke(
            "workspace_files_read",
            {"root_id": self.root.id, "path": "notes.txt", "absolute": True},
        )
        self.assertIn("error", extra)

    def test_every_attempt_is_audited(self):
        self.invoke("workspace_files_list", {"root_id": self.root.id, "path": ""})
        self.invoke("workspace_files_read", {"root_id": self.root.id, "path": "notes.txt"})
        self.assertEqual(
            self.audit_rows(),
            [
                ("workspace_files", "list", "allow"),
                ("workspace_files", "read", "allow"),
            ],
        )


if __name__ == "__main__":
    unittest.main()
