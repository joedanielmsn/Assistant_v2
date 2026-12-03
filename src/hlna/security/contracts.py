"""Typed, deterministic contracts for capability authorization.

Only JSON-compatible arguments are accepted. This keeps approval fingerprints
stable and prevents arbitrary Python objects from entering the policy boundary.
"""

from __future__ import annotations

import hashlib
import json
import math
import re
import time
import uuid
from collections.abc import Mapping
from dataclasses import dataclass, field
from enum import Enum, IntEnum
from types import MappingProxyType
from typing import Any


class Effect(str, Enum):
    ALLOW = "allow"
    LOG = "log"
    ASK = "ask"
    BLOCK = "block"


class Risk(IntEnum):
    READ = 10
    WRITE = 20
    NETWORK = 30
    EXECUTE = 40
    SENSITIVE = 50
    UNKNOWN = 100


_IDENTIFIER = re.compile(r"^[a-z][a-z0-9_.-]{0,127}$")


def _validate_json_value(value: Any, path: str = "arguments") -> None:
    if value is None or isinstance(value, (str, bool, int)):
        return
    if isinstance(value, float):
        if not math.isfinite(value):
            raise ValueError(f"{path} contains a non-finite number")
        return
    if isinstance(value, (list, tuple)):
        for index, item in enumerate(value):
            _validate_json_value(item, f"{path}[{index}]")
        return
    if isinstance(value, Mapping):
        for key, item in value.items():
            if not isinstance(key, str):
                raise ValueError(f"{path} contains a non-string object key")
            _validate_json_value(item, f"{path}.{key}")
        return
    raise ValueError(f"{path} contains a non-JSON value: {type(value).__name__}")


def _freeze(value: Any) -> Any:
    if isinstance(value, Mapping):
        return MappingProxyType({key: _freeze(item) for key, item in value.items()})
    if isinstance(value, (list, tuple)):
        return tuple(_freeze(item) for item in value)
    return value


def _to_plain_json(value: Any) -> Any:
    if isinstance(value, Mapping):
        return {key: _to_plain_json(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_to_plain_json(item) for item in value]
    return value


def canonical_json(value: Any) -> str:
    """Serialize JSON data in a stable form suitable for hashing."""
    _validate_json_value(value)
    return json.dumps(
        _to_plain_json(value),
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
        allow_nan=False,
    )


@dataclass(frozen=True, slots=True)
class ActionRequest:
    """An action proposal created by a trusted host adapter, not by the model."""

    tool_id: str
    operation: str
    arguments: Mapping[str, Any]
    risk: Risk
    target: str | None = None
    workspace: str | None = None
    agent_id: str = "primary"
    mission_id: str | None = None
    interactive: bool = True
    request_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    created_at: float = field(default_factory=time.time)

    def __post_init__(self) -> None:
        if not _IDENTIFIER.fullmatch(self.tool_id):
            raise ValueError("tool_id must be a stable lowercase identifier")
        if not _IDENTIFIER.fullmatch(self.operation):
            raise ValueError("operation must be a stable lowercase identifier")
        if not isinstance(self.risk, Risk):
            raise ValueError("risk must be a Risk value")
        if not isinstance(self.interactive, bool):
            raise ValueError("interactive must be supplied by the trusted host")
        if not isinstance(self.arguments, Mapping):
            raise ValueError("arguments must be a mapping")
        copied = _freeze(dict(self.arguments))
        _validate_json_value(copied)
        # Freeze nested objects too: the reviewed arguments cannot drift later.
        object.__setattr__(self, "arguments", copied)
        if not self.request_id:
            raise ValueError("request_id cannot be empty")

    def fingerprint(self) -> str:
        """Bind approval to the exact action, arguments, target and context."""
        payload = {
            "agent_id": self.agent_id,
            "arguments": self.arguments,
            "interactive": self.interactive,
            "mission_id": self.mission_id,
            "operation": self.operation,
            "request_id": self.request_id,
            "risk": self.risk.name.lower(),
            "target": self.target,
            "tool_id": self.tool_id,
            "tool_version": "host-contract-v1",
            "workspace": self.workspace,
        }
        return hashlib.sha256(canonical_json(payload).encode("utf-8")).hexdigest()


@dataclass(frozen=True, slots=True)
class Decision:
    effect: Effect
    reason: str
    request_id: str
    fingerprint: str


@dataclass(frozen=True, slots=True)
class AuditEvent:
    occurred_at: float
    request_id: str
    tool_id: str
    operation: str
    risk: str
    effect: str
    reason: str
    fingerprint: str
    agent_id: str
    mission_id: str | None
    approved_by: str | None = None
    # Raw arguments, secrets, and filesystem targets are deliberately excluded.
