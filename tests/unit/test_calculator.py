from __future__ import annotations

import unittest

from hlna.security import (
    CapabilityBroker, Effect, MemoryAuditSink, PolicyEngine, PolicyRule, Risk
)
from hlna.tools import CalculatorCapability, CalculatorError


def make_calculator(effect=Effect.ALLOW):
    audit = MemoryAuditSink()
    policy = PolicyEngine([
        PolicyRule("calculator", "evaluate", effect, Risk.READ, "Bounded local arithmetic")
    ])
    broker = CapabilityBroker(policy, audit)
    return CalculatorCapability(broker), audit


class CalculatorCapabilityTests(unittest.TestCase):
    def test_arithmetic_and_precedence(self):
        calculator, audit = make_calculator()
        self.assertEqual(calculator.evaluate("2 + 3 * (4 - 1)"), 11)
        self.assertEqual(calculator.evaluate("-8 / 2"), -4)
        self.assertEqual(len(audit.events()), 2)

    def test_default_or_explicit_policy_denial_blocks_execution(self):
        calculator, _ = make_calculator(Effect.BLOCK)
        with self.assertRaises(PermissionError):
            calculator.evaluate("1 + 1")

    def test_names_calls_and_attribute_access_are_rejected(self):
        calculator, _ = make_calculator()
        for expression in ("x + 1", "__import__('os')", "(1).__class__"):
            with self.subTest(expression=expression):
                with self.assertRaises(CalculatorError):
                    calculator.evaluate(expression)

    def test_unsupported_syntax_is_rejected(self):
        calculator, _ = make_calculator()
        for expression in ("[1, 2]", "1 < 2", "1 if 2 else 3"):
            with self.subTest(expression=expression):
                with self.assertRaises(CalculatorError):
                    calculator.evaluate(expression)

    def test_expression_and_complexity_limits(self):
        calculator, _ = make_calculator()
        with self.assertRaises(CalculatorError):
            calculator.evaluate("1" * 257)
        with self.assertRaises(CalculatorError):
            calculator.evaluate("+".join(["1"] * 40))

    def test_numeric_bounds_and_exponent_limit(self):
        calculator, _ = make_calculator()
        for expression in ("10 ** 13", "9999999999999 * 2"):
            with self.subTest(expression=expression):
                with self.assertRaises(CalculatorError):
                    calculator.evaluate(expression)

    def test_division_by_zero_is_a_controlled_error(self):
        calculator, _ = make_calculator()
        with self.assertRaises(CalculatorError):
            calculator.evaluate("5 / 0")


if __name__ == "__main__":
    unittest.main()
