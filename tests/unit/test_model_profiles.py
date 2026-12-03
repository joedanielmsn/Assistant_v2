from __future__ import annotations

import unittest

from hlna.app.model_profiles import (
    ModelProfileError, ModelProfileManager, validate_inference_options,
)


class ModelProfileTests(unittest.TestCase):
    def test_profiles_have_resource_distinct_defaults_without_model_aliases(self):
        manager = ModelProfileManager()
        profiles = {item["profile_id"]: item for item in manager.list_profiles()}
        self.assertEqual(profiles["focused"]["defaults"]["num_ctx"], 32768)
        self.assertEqual(profiles["gaming"]["defaults"]["num_ctx"], 16384)
        self.assertTrue(profiles["focused"]["active"])
        self.assertNotIn("model", profiles["focused"])

    def test_selecting_profile_changes_resolved_defaults(self):
        manager = ModelProfileManager()
        manager.select("gaming")
        self.assertEqual(
            manager.resolve_options("gaming"),
            {"num_ctx": 16384, "num_predict": 512, "temperature": 0.7},
        )

    def test_overrides_are_validated_and_take_precedence(self):
        manager = ModelProfileManager()
        self.assertEqual(
            manager.resolve_options("focused", {"num_predict": 256, "temperature": 0}),
            {"num_ctx": 32768, "num_predict": 256, "temperature": 0},
        )

    def test_unknown_options_and_out_of_range_values_are_rejected(self):
        for options in (
            {"num_ctx": 1024}, {"num_predict": 9000},
            {"temperature": float("nan")}, {"num_ctx": True},
            {"keep_alive": "forever"}, {"top_p": 1.1},
        ):
            with self.subTest(options=options), self.assertRaises(ModelProfileError):
                validate_inference_options(options)

    def test_unknown_profile_is_rejected(self):
        with self.assertRaises(ModelProfileError):
            ModelProfileManager().select("turbo")


if __name__ == "__main__":
    unittest.main()
