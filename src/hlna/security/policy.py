"""Exact-match, default-deny policy evaluation."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

from .contracts import ActionRequest, Decision, Effect, Risk


@dataclass(frozen=True, slots=True)
class PolicyRule:
    """A narrow rule for one tool operation; wildcards are not supported."""

    tool_id: str
    operation: str
    effect: Effect
    max_risk: Risk
    reason: str

    def __post_init__(self) -> None:
        if not self.tool_id or not self.operation:
            raise ValueError("Policy rules require an exact tool and operation")
        if "*" in self.tool_id or "*" in self.operation:
            raise ValueError("Wildcard policy rules are not supported")
        if self.effect not in (Effect.ALLOW, Effect.LOG, Effect.ASK, Effect.BLOCK):
            raise ValueError("Invalid policy effect")
        if not isinstance(self.max_risk, Risk) or self.max_risk is Risk.UNKNOWN:
            raise ValueError("max_risk must be a known, bounded Risk value")
        if not self.reason.strip():
            raise ValueError("Policy rules require an explanation")


class PolicyEngine:
    """Evaluates requests without consulting model output or tool descriptions."""

    def __init__(self, rules: Iterable[PolicyRule] = ()) -> None:
        self._rules: dict[tuple[str, str], PolicyRule] = {}
        for rule in rules:
            key = (rule.tool_id, rule.operation)
            if key in self._rules:
                raise ValueError(f"Duplicate policy rule for {key[0]}.{key[1]}")
            self._rules[key] = rule

    def evaluate(self, request: ActionRequest) -> Decision:
        fingerprint = request.fingerprint()
        rule = self._rules.get((request.tool_id, request.operation))
        if rule is None:
            return Decision(
                Effect.BLOCK,
                "No exact policy rule exists; default deny applies.",
                request.request_id,
                fingerprint,
            )
        if request.risk > rule.max_risk:
            return Decision(
                Effect.BLOCK,
                "Requested risk exceeds the rule's declared risk ceiling.",
                request.request_id,
                fingerprint,
            )
        if rule.effect is Effect.ASK and not request.interactive:
            return Decision(
                Effect.BLOCK,
                "Approval is unavailable in this unattended context.",
                request.request_id,
                fingerprint,
            )
        return Decision(rule.effect, rule.reason, request.request_id, fingerprint)
