from __future__ import annotations

import ast
import inspect
import json
import os
import socket
import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

from hlna.security import CapabilityBroker, PolicyEngine, SQLiteAuditSink
from hlna.tools import (
    ALLOWED_FIELDS,
    SYSTEM_INFORMATION_TOOL_SPEC,
    ToolRegistry,
    collect_system_information,
)
from hlna.tools import system_info as system_info_module


class SystemInformationCollectionTests(unittest.TestCase):
    def test_only_allowlisted_fields_are_returned(self):
        details = collect_system_information()
        self.assertTrue(details)
        self.assertLessEqual(set(details), set(ALLOWED_FIELDS))
        self.assertIn("os_family", details)
        for key, value in details.items():
            with self.subTest(field=key):
                if key == "logical_cpus":
                    self.assertIsInstance(value, int)
                    self.assertGreater(value, 0)
                else:
                    self.assertIsInstance(value, str)
                    self.assertTrue(value)
                    self.assertLessEqual(len(value), system_info_module.MAX_FIELD_CHARS)
                    self.assertTrue(all(char.isprintable() for char in value))

    def test_no_identifying_data_is_collected(self):
        text = json.dumps(collect_system_information()).lower()
        candidates = {
            "user": os.environ.get("USERNAME") or os.environ.get("USER") or "",
            "host": socket.gethostname(),
            "cwd": os.getcwd(),
        }
        for label, value in candidates.items():
            if len(value) >= 3:
                with self.subTest(candidate=label):
                    self.assertNotIn(value.lower(), text)

    def test_long_values_are_truncated_and_control_characters_removed(self):
        with patch.object(system_info_module.platform, "version", return_value="x" * 500 + "\x00"):
            details = collect_system_information()
        self.assertEqual(len(details["os_version"]), system_info_module.MAX_FIELD_CHARS)
        self.assertNotIn("\x00", details["os_version"])

    def test_collection_never_shells_out_or_reads_the_environment(self):
        # Inspect real code references (imports, names, attribute access) rather
        # than prose, so the module docstring cannot make this assertion pass or
        # fail by accident.
        tree = ast.parse(inspect.getsource(system_info_module))
        referenced: set[str] = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                referenced.update(alias.name for alias in node.names)
            elif isinstance(node, ast.ImportFrom):
                referenced.add(node.module or "")
            elif isinstance(node, ast.Attribute):
                referenced.add(ast.unparse(node))
            elif isinstance(node, ast.Name):
                referenced.add(node.id)
        code = " ".join(sorted(referenced)).lower()
        for forbidden in (
            "subprocess",
            "powershell",
            "os.environ",
            "os.getenv",
            "getpass",
            "socket",
            "urllib",
            "popen",
        ):
            with self.subTest(forbidden=forbidden):
                self.assertNotIn(forbidden, code)
        self.assertNotIn("open", {name for name in referenced})
        self.assertLessEqual({"os", "platform"}, referenced)


class SystemInformationRegistrationTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.audit_path = Path(self.temp_dir.name) / "audit.sqlite3"
        self.audit = SQLiteAuditSink(self.audit_path)

    def tearDown(self):
        self.audit.close()
        self.temp_dir.cleanup()

    def registry(self, policy=None):
        engine = policy or PolicyEngine([SYSTEM_INFORMATION_TOOL_SPEC.policy_rule()])
        return ToolRegistry(CapabilityBroker(engine, self.audit), (SYSTEM_INFORMATION_TOOL_SPEC,))

    def audit_events(self):
        with closing(sqlite3.connect(self.audit_path)) as db:
            return db.execute(
                "SELECT tool_id, operation, effect FROM capability_events"
            ).fetchall()

    def test_declaration_is_read_only_zero_argument_and_allowed_once(self):
        spec = SYSTEM_INFORMATION_TOOL_SPEC
        self.assertEqual(spec.parameters["required"], [])
        self.assertEqual(spec.parameters["properties"], {})
        self.assertEqual(spec.risk.name.lower(), "read")
        rule = spec.policy_rule()
        self.assertEqual((rule.tool_id, rule.operation), ("system_information", "read"))

    def test_invocation_is_brokered_audited_and_data_minimized(self):
        result = json.loads(self.registry().invoke("system_information_read", {}))
        self.assertLessEqual(set(result["result"]), set(ALLOWED_FIELDS))
        self.assertEqual(self.audit_events(), [("system_information", "read", "allow")])

    def test_unexpected_arguments_are_refused_before_authorization(self):
        result = json.loads(
            self.registry().invoke("system_information_read", {"path": "C:\\Users"})
        )
        self.assertIn("error", result)
        self.assertEqual(self.audit_events(), [])

    def test_recent_activity_is_newest_first_and_bounded(self):
        from hlna.tools import CALCULATOR_TOOL_SPEC

        specs = (CALCULATOR_TOOL_SPEC, SYSTEM_INFORMATION_TOOL_SPEC)
        registry = ToolRegistry(
            CapabilityBroker(
                PolicyEngine([item.policy_rule() for item in specs]), self.audit
            ),
            specs,
        )
        registry.invoke("calculator_evaluate", {"expression": "1 + 1"})
        registry.invoke("system_information_read", {})

        events = self.audit.recent(limit=2)
        self.assertEqual([event.tool_id for event in events], ["system_information", "calculator"])
        self.assertEqual(events[0].effect, "allow")
        self.assertEqual(len(self.audit.recent(limit=1)), 1)
        with self.assertRaises(ValueError):
            self.audit.recent(limit=0)
        with self.assertRaises(ValueError):
            self.audit.recent(limit=201)

    def test_a_policy_without_the_exact_rule_denies_the_call(self):
        result = json.loads(
            self.registry(PolicyEngine([])).invoke("system_information_read", {})
        )
        self.assertIn("No exact policy rule exists", result["error"])
        self.assertEqual(self.audit_events(), [("system_information", "read", "block")])


if __name__ == "__main__":
    unittest.main()
