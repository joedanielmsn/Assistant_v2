from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from hlna.memory import MemoryNotFoundError, SQLiteMemoryStore
from hlna.memory import store as memory_store


class MemoryStoreTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.path = Path(self.temp_dir.name) / "memory.sqlite3"
        self.store = SQLiteMemoryStore(self.path)

    def tearDown(self):
        self.store.close()
        self.temp_dir.cleanup()

    def test_add_normalizes_kind_and_tags(self):
        item = self.store.add(
            "  Prefers metric units  ", kind="preference", tags=("Units", "units", "SI")
        )
        self.assertEqual(item.content, "Prefers metric units")
        self.assertEqual(item.kind, "preference")
        self.assertEqual(item.tags, ("units", "si"))
        self.assertEqual(item.source, "user")
        self.assertEqual(item.used_count, 0)
        self.assertEqual(self.store.count(), 1)

    def test_invalid_entries_are_rejected(self):
        cases = [
            (dict(content="   "), ValueError),
            (dict(content="x" * 1001), ValueError),
            (dict(content="bad\x00value"), ValueError),
            (dict(content="ok", kind="secret"), ValueError),
            (dict(content="ok", tags=["UPPER SPACE"]), ValueError),
            (dict(content="ok", tags=[f"t{index}" for index in range(9)]), ValueError),
            (dict(content="ok", tags=["ok", 7]), TypeError),
        ]
        for arguments, error in cases:
            with self.subTest(arguments=arguments):
                with self.assertRaises(error):
                    self.store.add(**arguments)
        self.assertEqual(self.store.count(), 0)

    def test_memory_is_bounded_by_a_hard_cap(self):
        with patch.object(memory_store, "MAX_MEMORIES", 2):
            self.store.add("one")
            self.store.add("two")
            with self.assertRaisesRegex(ValueError, "memory is full"):
                self.store.add("three")

    def test_list_returns_newest_first_and_filters_by_kind(self):
        self.store.add("first preference", kind="preference")
        second = self.store.add("second preference", kind="preference")
        project = self.store.add("project note", kind="project")
        listed = self.store.list()
        self.assertEqual([item.id for item in listed[:2]], [project.id, second.id])
        preferences = self.store.list(kind="preference")
        self.assertEqual({item.kind for item in preferences}, {"preference"})
        self.assertNotIn(project.id, [item.id for item in preferences])

    def test_search_ranks_content_tags_and_prior_use(self):
        self.store.add("Prefers metric units for measurements", kind="preference")
        tagged = self.store.add("Uses VS Code for editing", kind="fact", tags=("editor",))
        unrelated = self.store.add("Lives in a flat", kind="fact")
        self.assertEqual(
            [item.id for item in self.store.search("which editor do I use")], [tagged.id]
        )
        self.assertEqual(self.store.search("editor")[0].id, tagged.id)
        self.assertEqual(self.store.search("quantum chromodynamics"), ())
        self.assertEqual(self.store.search("   "), ())
        self.assertNotIn(unrelated.id, [item.id for item in self.store.search("editor")])

    def test_search_prefers_more_matching_tokens(self):
        weak = self.store.add("coffee", kind="preference")
        strong = self.store.add("coffee without sugar in the morning", kind="preference")
        results = self.store.search("coffee sugar morning")
        self.assertEqual(results[0].id, strong.id)
        self.assertIn(weak.id, [item.id for item in results])

    def test_update_is_partial_and_validates(self):
        item = self.store.add("first draft", kind="fact", tags=("a",))
        updated = self.store.update(item.id, content="second draft", tags=("b", "c"))
        self.assertEqual(updated.content, "second draft")
        self.assertEqual(updated.tags, ("b", "c"))
        self.assertEqual(updated.kind, "fact")
        self.assertEqual(self.store.get(item.id).content, "second draft")
        with self.assertRaisesRegex(ValueError, "update requires"):
            self.store.update(item.id)
        with self.assertRaises(MemoryNotFoundError):
            self.store.update("missing", content="x")

    def test_delete_and_clear_report_affected_rows(self):
        first = self.store.add("one")
        self.store.add("two")
        self.assertTrue(self.store.delete(first.id))
        self.assertFalse(self.store.delete(first.id))
        self.assertEqual(self.store.count(), 1)
        self.assertEqual(self.store.clear(), 1)
        self.assertEqual(self.store.count(), 0)

    def test_entries_survive_a_reopen(self):
        item = self.store.add("Prefers short answers", kind="preference", tags=("style",))
        self.store.close()
        self.store = SQLiteMemoryStore(self.path)
        restored = self.store.get(item.id)
        self.assertEqual(restored.content, "Prefers short answers")
        self.assertEqual(restored.tags, ("style",))

    def test_recall_is_labelled_bounded_and_counts_use(self):
        item = self.store.add("Prefers metric units", kind="preference", tags=("units",))
        block = self.store.recall_for_prompt("what units should I use?")
        self.assertIsNotNone(block)
        self.assertIn("- (preference) Prefers metric units", block)
        self.assertIn("tags: units", block)
        self.assertEqual(self.store.get(item.id).used_count, 1)
        self.assertIsNone(self.store.recall_for_prompt("unrelated topic entirely"))

    def test_recall_respects_the_character_budget(self):
        for index in range(5):
            self.store.add(f"shopping list note {index} " + "x" * 400, kind="project")
        block = self.store.recall_for_prompt("shopping list note")
        assert block is not None
        self.assertLessEqual(len(block), memory_store.MAX_RECALL_CHARS)

    def test_closed_store_rejects_further_use(self):
        self.store.close()
        with self.assertRaisesRegex(RuntimeError, "closed"):
            self.store.list()


if __name__ == "__main__":
    unittest.main()
