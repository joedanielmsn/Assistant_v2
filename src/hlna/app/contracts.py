"""Versioned, serialization-friendly contracts for desktop/UI IPC."""

from __future__ import annotations

import json
import uuid
from collections.abc import Mapping
from dataclasses import dataclass, field
from types import MappingProxyType
from typing import Any


def _freeze(value: Any) -> Any:
    if isinstance(value, Mapping):
        if any(not isinstance(key, str) for key in value):
            raise ValueError("JSON object keys must be strings")
        return MappingProxyType({key: _freeze(item) for key, item in value.items()})
    if isinstance(value, (tuple, list)):
        return tuple(_freeze(item) for item in value)
    return value


def _plain_json(value: Any) -> Any:
    if isinstance(value, Mapping):
        return {key: _plain_json(item) for key, item in value.items()}
    if isinstance(value, tuple):
        return [_plain_json(item) for item in value]
    if isinstance(value, list):
        return [_plain_json(item) for item in value]
    return value


def _snapshot_json(value: Any, label: str) -> Mapping[str, Any]:
    if not isinstance(value, Mapping):
        raise TypeError(f"{label} must be a mapping")
    frozen = _freeze(value)
    try:
        json.dumps(_plain_json(frozen), allow_nan=False)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{label} must contain finite JSON-compatible values") from exc
    return frozen


@dataclass(frozen=True, slots=True)
class ChatStartRequest:
    conversation_id: str
    content: str
    model: str
    system_prompt: str | None = None
    options: Mapping[str, Any] = field(default_factory=dict)
    keep_alive: str | int | None = None
    skill_ids: tuple[str, ...] = ()
    contract_version: int = 1

    def __post_init__(self) -> None:
        for name in ("conversation_id", "content", "model"):
            value = getattr(self, name)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{name} must be a non-empty string")
        if self.system_prompt is not None and not isinstance(self.system_prompt, str):
            raise TypeError("system_prompt must be a string or None")
        if not isinstance(self.skill_ids, (tuple, list)) or len(self.skill_ids) > 8:
            raise ValueError("skill_ids must be a sequence containing at most 8 IDs")
        skill_ids = tuple(self.skill_ids)
        if any(
            not isinstance(skill_id, str)
            or not skill_id
            or len(skill_id) > 64
            or not skill_id.isascii()
            or not skill_id.replace("-", "").replace("_", "").replace(".", "").isalnum()
            for skill_id in skill_ids
        ):
            raise ValueError("skill_ids must contain valid ASCII identifiers")
        if len(set(skill_ids)) != len(skill_ids):
            raise ValueError("skill_ids must not contain duplicates")
        object.__setattr__(self, "skill_ids", skill_ids)
        object.__setattr__(self, "options", _snapshot_json(self.options, "options"))
        if self.keep_alive is not None and (
            isinstance(self.keep_alive, bool) or not isinstance(self.keep_alive, (str, int))
        ):
            raise TypeError("keep_alive must be a string, integer or None")
        if type(self.contract_version) is not int or self.contract_version != 1:
            raise ValueError("unsupported ChatStartRequest contract version")

    def to_dict(self) -> dict[str, Any]:
        return {
            "contract_version": self.contract_version,
            "conversation_id": self.conversation_id,
            "content": self.content,
            "model": self.model,
            "skill_ids": list(self.skill_ids),
            "system_prompt": self.system_prompt,
            "options": _plain_json(self.options),
            "keep_alive": self.keep_alive,
        }


@dataclass(frozen=True, slots=True)
class ChatCancelRequest:
    stream_id: str
    contract_version: int = 1

    def __post_init__(self) -> None:
        if not isinstance(self.stream_id, str) or not self.stream_id.strip():
            raise ValueError("stream_id must be a non-empty string")
        if type(self.contract_version) is not int or self.contract_version != 1:
            raise ValueError("unsupported ChatCancelRequest contract version")

    def to_dict(self) -> dict[str, Any]:
        return {"contract_version": self.contract_version, "stream_id": self.stream_id}


@dataclass(frozen=True, slots=True)
class AppEvent:
    """One versioned event crossing the host/UI boundary."""

    stream_id: str
    conversation_id: str
    kind: str
    content: str = ""
    metadata: Mapping[str, Any] = field(default_factory=dict)
    error_type: str | None = None
    error_message: str | None = None
    event_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    contract_version: int = 1

    def __post_init__(self) -> None:
        if self.kind not in {"delta", "completed", "cancelled", "error"}:
            raise ValueError("unsupported application event kind")
        if type(self.contract_version) is not int or self.contract_version != 1:
            raise ValueError("unsupported AppEvent contract version")
        if not isinstance(self.content, str):
            raise TypeError("event content must be a string")
        object.__setattr__(self, "metadata", _snapshot_json(self.metadata, "metadata"))

    def to_dict(self) -> dict[str, Any]:
        return {
            "contract_version": self.contract_version,
            "event_id": self.event_id,
            "stream_id": self.stream_id,
            "conversation_id": self.conversation_id,
            "kind": self.kind,
            "content": self.content,
            "metadata": _plain_json(self.metadata),
            "error_type": self.error_type,
            "error_message": self.error_message,
        }
