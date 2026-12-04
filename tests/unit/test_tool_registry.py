from __future__ import annotations

import json
import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from unittest.mock import Mock

from hlna.security import CapabilityBroker, Effect, PolicyEngine, Risk, SQLiteAuditSink
from hlna.tools import CALCULATOR_TOOL_SPEC, ToolRegistry, ToolSpec


def spec(**overrides):
    values = {
        "tool_id": "demo",
        "operation": "read",
        "function_name": "demo_read",
        "description": "Read one bounded demo value.",
        "parameters": {
            "type": "object",
            "properties": {"name": {"type": "string"}},
            "required": ["name"],
            "additionalProperties": False,
        },
        "risk": Risk.READ,
        "effect": Effect.ALLOW,
        "reason": "Reading one demo value is allowed by test policy.",
        "run": lambda arguments: arguments["name"],
    }
    values.update(overrides)
    return ToolSpec(**values)


class ToolSpecTests(unittest.TestCase):
    def test_provider_definition_is_an_isolated_copy(self):
        definition = spec().provider_definition()
        self.assertEqual(definition["function"]["name"], "demo_read")
        definition["function"]["parameters"]["properties"]["name"]["type"] = "number"
        self.assertEqual(
            spec().provider_definition()["function"]["parameters"]["properties"]["name"]["type"],
            "string",
        )

    def test_schema_must_forbid_unknown_arguments(self):
        with self.assertRaisesRegex(ValueError, "unknown arguments"):
            spec(parameters={
                "type": "object",
                "properties": {"name": {"type": "string"}},
                "required": ["name"],
            })

    def test_identifiers_and_reasons_are_validated(self):
        with self.assertRaisesRegex(ValueError, "tool_id"):
            spec(tool_id="Shell*")
        with self.assertRaisesRegex(ValueError, "function_name"):
            spec(function_name="Bad-Name")
        with self.assertRaisesRegex(ValueError, "policy explanation"):
            spec(reason="  ")
        with self.assertRaisesRegex(ValueError, "known Risk"):
            spec(risk=Risk.UNKNOWN)


class ToolRegistryTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.audit_path = Path(self.temp_dir.name) / "audit.sqlite3"
        self.audit = SQLiteAuditSink(self.audit_path)
        self.cleanup = [self.audit]

    def tearDown(self):
        for resource in reversed(self.cleanup):
            resource.close()
        self.temp_dir.cleanup()

    def registry(self, *specs, policy=None):
        resolved = tuple(specs) or (CALCULATOR_TOOL_SPEC,)
        engine = policy or PolicyEngine([item.policy_rule() for item in resolved])
        broker = CapabilityBroker(engine, self.audit)
        return ToolRegistry(broker, resolved)

    def audit_events(self):
        with closing(sqlite3.connect(self.audit_path)) as db:
            return db.execute(
                "SELECT tool_id, operation, effect FROM capability_events ORDER BY occurred_at"
            ).fetchall()

    def test_policy_rules_are_derived_from_the_same_declarations(self):
        rules = self.registry().policy_rules()
        self.assertEqual(len(rules), 1)
        self.assertEqual((rules[0].tool_id, rules[0].operation), ("calculator", "evaluate"))
        self.assertIs(rules[0].effect, Effect.ALLOW)

    def test_calculator_invocation_is_brokered_and_audited(self):
        result = json.loads(self.registry().invoke("calculator_evaluate", {"expression": "6 * 7"}))
        self.assertEqual(result, {"result": 42})
        self.assertEqual(self.audit_events(), [("calculator", "evaluate", "allow")])

    def test_unknown_tools_are_never_executed_or_audited(self):
        result = json.loads(self.registry().invoke("run_shell", {"command": "whoami"}))
        self.assertEqual(result, {"error": "This tool is not available."})
        self.assertEqual(self.audit_events(), [])

    def test_arguments_must_match_the_declared_schema_exactly(self):
        handler = Mock(return_value=1)
        registry = self.registry(spec(run=handler))
        for arguments in ({"name": "a", "extra": 1}, {}, {"other": "a"}):
            with self.subTest(arguments=arguments):
                result = json.loads(registry.invoke("demo_read", arguments))
                self.assertIn("error", result)
        handler.assert_not_called()
        self.assertEqual(self.audit_events(), [])

    def test_a_policy_without_an_exact_rule_denies_the_call(self):
        handler = Mock(return_value=1)
        registry = self.registry(spec(run=handler), policy=PolicyEngine([]))
        result = json.loads(registry.invoke("demo_read", {"name": "a"}))
        self.assertIn("No exact policy rule exists", result["error"])
        handler.assert_not_called()
        self.assertEqual(self.audit_events(), [("demo", "read", "block")])

    def test_handler_failures_are_reported_without_leaking_internals(self):
        def explode(_arguments):
            raise RuntimeError("secret internal detail")

        registry = self.registry(spec(run=explode))
        result = json.loads(registry.invoke("demo_read", {"name": "a"}))
        self.assertEqual(result, {"error": "The tool could not complete the request."})
        self.assertNotIn("secret", json.dumps(result))
        self.assertEqual(self.audit_events(), [("demo", "read", "allow")])

    def test_validation_errors_from_a_handler_reach_the_model(self):
        def reject(_arguments):
            raise ValueError("name is outside the supported range")

        registry = self.registry(spec(run=reject))
        result = json.loads(registry.invoke("demo_read", {"name": "a"}))
        self.assertEqual(result, {"error": "name is outside the supported range"})

    def test_oversized_results_are_replaced_with_a_bounded_error(self):
        registry = self.registry(spec(run=lambda _arguments: "x" * 10_000))
        result = json.loads(registry.invoke("demo_read", {"name": "a"}))
        self.assertIn("size limit", result["error"])

    def test_duplicate_declarations_are_rejected(self):
        registry = self.registry()
        with self.assertRaisesRegex(ValueError, "duplicate tool function name"):
            registry.register(CALCULATOR_TOOL_SPEC)
        with self.assertRaisesRegex(ValueError, "duplicate tool action"):
            registry.register(
                spec(
                    tool_id="calculator",
                    operation="evaluate",
                    function_name="calculator_evaluate_alt",
                )
            )

    def test_descriptions_expose_metadata_without_handlers(self):
        described = self.registry().describe()
        self.assertEqual(described[0]["function_name"], "calculator_evaluate")
        self.assertEqual(described[0]["arguments"], ["expression"])
        self.assertNotIn("run", described[0])


if __name__ == "__main__":
    unittest.main()
