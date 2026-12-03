from __future__ import annotations

import unittest

from hlna.discovery.capability_search import (
    CapabilityDocument,
    normalize_tokens,
    search_capabilities,
)


def doc(name: str, *, description: str = "", aliases: tuple[str, ...] = ()) -> CapabilityDocument:
    return CapabilityDocument(
        canonical_id=name, name=name, source="test",
        description=description, aliases=aliases,
    )


class CapabilitySearchTests(unittest.TestCase):
    def test_normalize_tokens_handles_case_and_common_separators(self):
        self.assertEqual(
            normalize_tokens("sendGmail_message.file-name"),
            ("send", "gmail", "message", "file", "name"),
        )

    def test_exact_prefix_substring_then_text_score(self):
        docs = [
            doc("mail_search", description="find inbox messages"),
            doc("search_mail", description="find inbox messages"),
            doc("archived_search_mail", description="find inbox messages"),
            doc("inbox_lookup", description="search mail messages in an inbox"),
        ]
        self.assertEqual(search_capabilities(docs, "mail_search")[0].name, "mail_search")
        self.assertEqual(
            [item.name for item in search_capabilities(docs, "search", limit=4)],
            ["search_mail", "archived_search_mail", "mail_search", "inbox_lookup"],
        )

    def test_alias_exact_match_and_deterministic_ties(self):
        docs = [
            doc("plugin:beta:lookup", aliases=("lookup",), description="records"),
            doc("plugin:alpha:find", description="records"),
            doc("manual_lookup", aliases=("manual",), description="records"),
        ]
        self.assertEqual(search_capabilities(docs, "lookup", limit=5)[0].canonical_id, "plugin:beta:lookup")
        self.assertEqual(
            [item.canonical_id for item in search_capabilities(docs, "records", limit=5)],
            sorted(item.canonical_id for item in docs),
        )

    def test_result_limit_is_bounded_and_empty_query_returns_no_catalog(self):
        docs = [doc(f"tool_{index}", description="shared token") for index in range(10)]
        self.assertEqual(len(search_capabilities(docs, "shared", limit=99)), 5)
        self.assertEqual(len(search_capabilities(docs, "shared", limit=0)), 1)
        self.assertEqual(search_capabilities(docs, "   ", limit=5), [])

    def test_word_forms_match_without_a_model_call(self):
        docs = [
            doc("calculate", description="Evaluate math expressions"),
            doc("create_chart", description="Create charts from tabular data"),
            doc("tracker_delete", description="Delete a tracker entry"),
        ]
        cases = {
            "calculator": "calculate",
            "calculation": "calculate",
            "calculating": "calculate",
            "charts": "create_chart",
            "deletion": "tracker_delete",
        }
        for query, expected in cases.items():
            with self.subTest(query=query):
                self.assertEqual(search_capabilities(docs, query)[0].name, expected)

    def test_unrelated_queries_do_not_dump_the_catalog(self):
        docs = [
            doc("calculate", description="Evaluate math expressions"),
            doc("create_chart", description="Create charts from tabular data"),
            doc("youtube_transcript", description="Fetch video captions"),
        ]
        for query in ("Mezze House", "invoice INV-2207", "purchase order", "lunch meeting 2026-03-13"):
            with self.subTest(query=query):
                self.assertEqual(search_capabilities(docs, query), [])

    def test_short_words_are_not_folded_into_other_words(self):
        docs = [doc("calendar_create_event", description="Create a new event. It does not invite anyone.")]
        self.assertEqual(search_capabilities(docs, "news"), [])
        self.assertEqual(search_capabilities(docs, "notes"), [])
        self.assertEqual([item.name for item in search_capabilities(docs, "invites")], ["calendar_create_event"])

    def test_search_uses_only_standard_library_modules(self):
        import hlna.discovery.capability_search as module
        self.assertFalse(any(name.startswith(("requests", "httpx")) for name in module.__dict__))
        self.assertFalse(any("provider" in name.lower() or "telemetry" in name.lower() for name in module.__dict__))


if __name__ == "__main__":
    unittest.main()
