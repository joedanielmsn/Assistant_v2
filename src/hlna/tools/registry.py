"""Typed capability registry: one trusted declaration per model-visible tool.

Every tool states its stable identity, the exact default-deny policy rule it
needs, the JSON schema the provider may see, and the handler that runs *after*
the capability broker authorizes the call. Chat, policy and skill provenance all
read from this registry, so a new capability cannot be declared in one place and
silently bypass authorization in another.
"""

from __future__ import annotations

import json
import re
from collections.abc import Callable, Iterable, Mapping
from dataclasses import dataclass
from typing import Any, Protocol

from hlna.security import ActionRequest, CapabilityBroker, Effect, PolicyRule, Risk

MAX_TOOL_RESULT_BYTES = 8 * 1024
_TOOL_IDENTIFIER = re.compile(r"^[a-z][a-z0-9_.-]{0,127}$")
_FUNCTION_NAME = re.compile(r"^[a-z][a-z0-9_]{0,63}$")


class Toolset(Protocol):
    """The narrow surface chat orchestration needs; a registry satisfies it."""

    def definitions(self) -> tuple[Mapping[str, Any], ...]:
        """Provider-facing function definitions for the currently enabled tools."""

    def invoke(self, function_name: str, arguments: Mapping[str, Any]) -> str:
        """Authorize and run one call, returning a bounded JSON string."""


def _json_copy(value: Any) -> Any:
    try:
        return json.loads(json.dumps(value, ensure_ascii=False, allow_nan=False))
    except (TypeError, ValueError) as exc:
        raise ValueError("tool metadata must be finite JSON data") from exc


@dataclass(frozen=True, slots=True)
class ToolSpec:
    """A single capability: identity, schema, policy rule and trusted handler."""

    tool_id: str
    operation: str
    function_name: str
    description: str
    parameters: Mapping[str, Any]
    risk: Risk
    reason: str
    run: Callable[[Mapping[str, Any]], Any]
    effect: Effect = Effect.ALLOW

    def __post_init__(self) -> None:
        if not isinstance(self.tool_id, str) or not _TOOL_IDENTIFIER.fullmatch(self.tool_id):
            raise ValueError("tool_id must be a stable lowercase identifier")
        if not isinstance(self.operation, str) or not _TOOL_IDENTIFIER.fullmatch(self.operation):
            raise ValueError("operation must be a stable lowercase identifier")
        if not isinstance(self.function_name, str) or not _FUNCTION_NAME.fullmatch(self.function_name):
            raise ValueError("function_name must be a lowercase provider-safe name")
        if not isinstance(self.description, str) or not self.description.strip():
            raise ValueError("tools require a description for the provider")
        if len(self.description) > 512:
            raise ValueError("tool descriptions are limited to 512 characters")
        if not isinstance(self.risk, Risk) or self.risk is Risk.UNKNOWN:
            raise ValueError("risk must be a known Risk value")
        if not isinstance(self.effect, Effect):
            raise ValueError("effect must be an Effect value")
        if not isinstance(self.reason, str) or not self.reason.strip():
            raise ValueError("every tool requires a policy explanation")
        if not callable(self.run):
            raise TypeError("run must be callable")

        parameters = _json_copy(dict(self.parameters))
        if not isinstance(parameters, dict) or parameters.get("type") != "object":
            raise ValueError("parameters must be an object JSON schema")
        properties = parameters.get("properties")
        if not isinstance(properties, dict):
            raise ValueError("parameters require a properties object")
        if parameters.get("additionalProperties") is not False:
            raise ValueError("tool schemas must forbid unknown arguments")
        required = parameters.get("required")
        if not isinstance(required, list):
            raise ValueError("tool schemas must declare a required array")
        if len(set(required)) != len(required) or not set(required) <= set(properties):
            raise ValueError("required arguments must be unique declared properties")
        # A tool either takes no arguments at all or every declared argument is
        # required. Optional arguments would make the exact-match check below
        # ambiguous, so they are rejected rather than silently tolerated.
        if set(required) != set(properties):
            raise ValueError("declare every property as required, or declare none")
        object.__setattr__(self, "parameters", parameters)

    @property
    def required_arguments(self) -> tuple[str, ...]:
        return tuple(self.parameters["required"])

    def provider_definition(self) -> dict[str, Any]:
        """Return an isolated copy so provider payloads cannot mutate the registry."""
        return {
            "type": "function",
            "function": {
                "name": self.function_name,
                "description": self.description,
                "parameters": _json_copy(self.parameters),
            },
        }

    def policy_rule(self) -> PolicyRule:
        return PolicyRule(
            tool_id=self.tool_id,
            operation=self.operation,
            effect=self.effect,
            max_risk=self.risk,
            reason=self.reason,
        )

    def public_dict(self) -> dict[str, Any]:
        """Metadata safe to show a user or a discovery index; no handler details."""
        return {
            "tool_id": self.tool_id,
            "operation": self.operation,
            "function_name": self.function_name,
            "description": self.description,
            "risk": self.risk.name.lower(),
            "effect": self.effect.value,
            "arguments": list(self.required_arguments),
            "reason": self.reason,
        }


class ToolRegistry:
    """The only path from a model tool call to a trusted handler."""

    def __init__(self, broker: CapabilityBroker, specs: Iterable[ToolSpec] = ()) -> None:
        if not isinstance(broker, CapabilityBroker):
            raise TypeError("broker must be a CapabilityBroker")
        self._broker = broker
        self._by_function: dict[str, ToolSpec] = {}
        self._by_action: dict[tuple[str, str], ToolSpec] = {}
        for spec in tuple(specs):
            self.register(spec)

    def register(self, spec: ToolSpec) -> None:
        if not isinstance(spec, ToolSpec):
            raise TypeError("only ToolSpec values can be registered")
        if spec.function_name in self._by_function:
            raise ValueError(f"duplicate tool function name: {spec.function_name}")
        if (spec.tool_id, spec.operation) in self._by_action:
            raise ValueError(f"duplicate tool action: {spec.tool_id}.{spec.operation}")
        self._by_function[spec.function_name] = spec
        self._by_action[(spec.tool_id, spec.operation)] = spec

    @property
    def specs(self) -> tuple[ToolSpec, ...]:
        return tuple(self._by_function.values())

    def get(self, function_name: str) -> ToolSpec | None:
        return self._by_function.get(function_name)

    def policy_rules(self) -> tuple[PolicyRule, ...]:
        """Default-deny policy derived from the same declarations that run tools."""
        return tuple(spec.policy_rule() for spec in self.specs)

    def definitions(self) -> tuple[Mapping[str, Any], ...]:
        return tuple(spec.provider_definition() for spec in self.specs)

    def describe(self) -> list[dict[str, Any]]:
        return [spec.public_dict() for spec in self.specs]

    def invoke(self, function_name: str, arguments: Mapping[str, Any]) -> str:
        """Validate, authorize through the broker, then run exactly one handler."""
        spec = self._by_function.get(function_name) if isinstance(function_name, str) else None
        if spec is None:
            return _error("This tool is not available.")
        if not isinstance(arguments, Mapping):
            return _error("Tool arguments must be an object.")
        if set(arguments) != set(spec.required_arguments):
            return _error(
                "Expected exactly these string-keyed arguments: "
                + ", ".join(spec.required_arguments)
                + "."
            )
        request = ActionRequest(
            tool_id=spec.tool_id,
            operation=spec.operation,
            arguments=dict(arguments),
            risk=spec.risk,
            interactive=True,
        )
        try:
            value = self._broker.dispatch(request, lambda _request: spec.run(arguments))
        except (ValueError, PermissionError) as exc:
            return _error(str(exc)[:300])
        except Exception:
            # Never leak handler internals to the model; the broker audit already
            # records the authorization outcome for the trusted host.
            return _error("The tool could not complete the request.")
        return _encode_result(value)


def _encode_result(value: Any) -> str:
    try:
        payload = json.dumps({"result": _json_copy(value)}, ensure_ascii=False, allow_nan=False)
    except (TypeError, ValueError):
        return _error("The tool returned a value that cannot be reported.")
    if len(payload.encode("utf-8")) > MAX_TOOL_RESULT_BYTES:
        return _error("The tool result exceeded the size limit.")
    return payload


def _error(message: str) -> str:
    return json.dumps({"error": message}, ensure_ascii=False, allow_nan=False)
