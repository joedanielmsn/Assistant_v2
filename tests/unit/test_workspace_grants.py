from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from hlna.workspace import WorkspaceGrantError, WorkspaceGrants
from hlna.workspace import grants as grants_module


class WorkspaceGrantTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.base = Path(self.temp_dir.name)
        self.folder = self.base / "project"
        (self.folder / "sub").mkdir(parents=True)
        (self.folder / "notes.txt").write_text("hello", encoding="utf-8")
        self.state = self.base / "workspace-roots.json"
        self.grants = WorkspaceGrants(self.state)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_add_list_and_persist_a_grant(self):
        root = self.grants.add(str(self.folder))
        self.assertEqual(root.label, "project")
        self.assertEqual(Path(root.path), self.folder.resolve())
        self.assertEqual([item.id for item in self.grants.list()], [root.id])

        reopened = WorkspaceGrants(self.state)
        restored = reopened.list()
        self.assertEqual(len(restored), 1)
        self.assertEqual(restored[0].path, root.path)

    def test_duplicate_relative_missing_and_non_folder_paths_are_rejected(self):
        self.grants.add(str(self.folder))
        with self.assertRaisesRegex(WorkspaceGrantError, "already granted"):
            self.grants.add(str(self.folder))
        with self.assertRaisesRegex(WorkspaceGrantError, "absolute"):
            self.grants.add("project")
        with self.assertRaisesRegex(WorkspaceGrantError, "does not exist"):
            self.grants.add(str(self.base / "missing"))
        file_path = self.folder / "notes.txt"
        with self.assertRaisesRegex(WorkspaceGrantError, "must be a folder"):
            self.grants.add(str(file_path))

    def test_filesystem_roots_and_network_paths_are_rejected(self):
        anchor = Path(tempfile.gettempdir()).anchor or "/"
        with self.assertRaisesRegex(WorkspaceGrantError, "filesystem root"):
            self.grants.add(anchor)
        with self.assertRaisesRegex(WorkspaceGrantError, "network paths"):
            self.grants.add("\\\\server\\share")

    def test_grant_count_is_bounded(self):
        second = self.base / "second"
        second.mkdir()
        with patch.object(grants_module, "MAX_ROOTS", 1):
            self.grants.add(str(self.folder))
            with self.assertRaisesRegex(WorkspaceGrantError, "at most 1"):
                self.grants.add(str(second))

    def test_resolve_keeps_paths_inside_the_grant(self):
        root = self.grants.add(str(self.folder))
        self.assertEqual(
            self.grants.resolve(root.id, "sub"), (self.folder / "sub").resolve()
        )
        for escape in ("../outside.txt", "..\\outside.txt", "/etc/passwd", "C:/Windows"):
            with self.subTest(escape=escape):
                with self.assertRaises(PermissionError):
                    self.grants.resolve(root.id, escape)
        with self.assertRaisesRegex(WorkspaceGrantError, "unknown workspace folder"):
            self.grants.resolve("missing-root", "notes.txt")

    def test_remove_is_reported_and_persisted(self):
        root = self.grants.add(str(self.folder))
        self.assertTrue(self.grants.remove(root.id))
        self.assertFalse(self.grants.remove(root.id))
        self.assertEqual(WorkspaceGrants(self.state).list(), ())

    def test_corrupt_state_is_rejected_rather_than_silently_reset(self):
        self.grants.add(str(self.folder))
        self.state.write_text('{"schema_version": 99, "roots": []}', encoding="utf-8")
        with self.assertRaisesRegex(WorkspaceGrantError, "schema version"):
            WorkspaceGrants(self.state)
        self.state.write_text("not json", encoding="utf-8")
        with self.assertRaisesRegex(WorkspaceGrantError, "unreadable or invalid"):
            WorkspaceGrants(self.state)


if __name__ == "__main__":
    unittest.main()
