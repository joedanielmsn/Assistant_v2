"""A bounded arithmetic capability with no I/O or code execution."""

from __future__ import annotations

import ast
import math
import operator
from collections.abc import Mapping
from typing import Callable

from hlna.security import ActionRequest, CapabilityBroker, Effect, Risk
from hlna.tools.registry import ToolSpec


class CalculatorError(ValueError):
    """The expression is invalid, unsupported or outside safe bounds."""


_BINARY: dict[type[ast.operator], Callable[[float, float], float]] = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
}
_UNARY: dict[type[ast.unaryop], Callable[[float], float]] = {
    ast.UAdd: operator.pos,
    ast.USub: operator.neg,
}
_MAX_EXPRESSION_LENGTH = 256
_MAX_AST_NODES = 64
_MAX_ABS_VALUE = 1e12
_MAX_EXPONENT = 12
CALCULATOR_FUNCTION_NAME = "calculator_evaluate"


def _bounded(value: float) -> float | int:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise CalculatorError("expression did not produce a number")
    if not math.isfinite(value) or abs(value) > _MAX_ABS_VALUE:
        raise CalculatorError("calculation result is outside the supported range")
    if isinstance(value, float) and value.is_integer():
        return int(value)
    return value


def _evaluate(node: ast.AST) -> float | int:
    if isinstance(node, ast.Expression):
        return _evaluate(node.body)
    if isinstance(node, ast.Constant) and type(node.value) in (int, float):
        return _bounded(node.value)
    if isinstance(node, ast.UnaryOp) and type(node.op) in _UNARY:
        return _bounded(_UNARY[type(node.op)](_evaluate(node.operand)))
    if isinstance(node, ast.BinOp) and type(node.op) in _BINARY:
        left = _evaluate(node.left)
        right = _evaluate(node.right)
        if isinstance(node.op, ast.Pow) and abs(right) > _MAX_EXPONENT:
            raise CalculatorError("exponent is outside the supported range")
        try:
            return _bounded(_BINARY[type(node.op)](left, right))
        except (ArithmeticError, OverflowError) as exc:
            raise CalculatorError("arithmetic operation is undefined or out of range") from exc
    raise CalculatorError("expression contains an unsupported operation")


def evaluate_expression(expression: str) -> float | int:
    """Validate and evaluate one arithmetic expression without any brokering.

    Callers must authorize first; this function is the pure, side-effect-free
    core shared by the brokered capability and the tool registry entry.
    """
    if not isinstance(expression, str) or not expression.strip():
        raise CalculatorError("expression must be a non-empty string")
    if len(expression) > _MAX_EXPRESSION_LENGTH:
        raise CalculatorError("expression is too long")
    try:
        tree = ast.parse(expression, mode="eval")
    except (SyntaxError, ValueError) as exc:
        raise CalculatorError("expression is not valid arithmetic") from exc
    if sum(1 for _ in ast.walk(tree)) > _MAX_AST_NODES:
        raise CalculatorError("expression is too complex")
    return _evaluate(tree)


class CalculatorCapability:
    """Routes a pure arithmetic operation through the central capability broker."""

    def __init__(self, broker: CapabilityBroker) -> None:
        self._broker = broker

    def evaluate(self, expression: str) -> float | int:
        request = ActionRequest(
            tool_id="calculator",
            operation="evaluate",
            arguments={"expression": expression},
            risk=Risk.READ,
            interactive=True,
        )
        return self._broker.dispatch(
            request,
            lambda _request: evaluate_expression(expression),
        )


def _run_calculator(arguments: "Mapping[str, object]") -> float | int:
    expression = arguments["expression"]
    if not isinstance(expression, str):
        raise CalculatorError("expression must be a string")
    return evaluate_expression(expression)


CALCULATOR_TOOL_SPEC = ToolSpec(
    tool_id="calculator",
    operation="evaluate",
    function_name=CALCULATOR_FUNCTION_NAME,
    description=(
        "Evaluate a bounded arithmetic expression without accessing files, "
        "networks, or executing code."
    ),
    parameters={
        "type": "object",
        "properties": {
            "expression": {
                "type": "string",
                "description": (
                    "A plain arithmetic expression using numbers and basic "
                    "arithmetic operators."
                ),
            },
        },
        "required": ["expression"],
        "additionalProperties": False,
    },
    risk=Risk.READ,
    effect=Effect.ALLOW,
    reason="Pure bounded arithmetic is allowed by the local host policy.",
    run=_run_calculator,
)
