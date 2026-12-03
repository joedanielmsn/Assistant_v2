"""Versioned, atomic persistence for non-secret host preferences."""

from __future__ import annotations

import json
import math
import os
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

from .host import HostConfig


CURRENT_SCHEMA_VERSION = 1
MAX_CONFIG_BYTES = 64 * 1024
_CONFIG_FIELDS = {
    "ollama_base_url", "provider_timeout", "max_history_messages",
    "max_concurrent_chats", "stream_queue_capacity", "shutdown_timeout",
}


class HostConfigError(ValueError):
    """Invalid, unsupported or unreadable persisted host configuration."""


def _reject_constant(value: str) -> None:
    raise ValueError(f"non-finite JSON number is not allowed: {value}")


def _object_without_duplicates(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate configuration key: {key}")
        result[key] = value
    return result


@dataclass(frozen=True, slots=True)
class HostConfigStore:
    """Strict JSON settings store; data paths and credentials are not persisted."""

    path: Path | str

    def __post_init__(self) -> None:
        object.__setattr__(self, "path", Path(self.path).expanduser())

    def load(self, defaults: HostConfig) -> HostConfig:
        path = Path(self.path)
        if not path.exists():
            self.save(defaults)
            return defaults
        try:
            if path.stat().st_size > MAX_CONFIG_BYTES:
                raise HostConfigError("configuration file exceeds the size limit")
            document = json.loads(
                path.read_text(encoding="utf-8"),
                object_pairs_hook=_object_without_duplicates,
                parse_constant=_reject_constant,
            )
        except HostConfigError:
            raise
        except (OSError, UnicodeError, json.JSONDecodeError, ValueError) as exc:
            raise HostConfigError("configuration file is unreadable or invalid") from exc
        if not isinstance(document, dict):
            raise HostConfigError("configuration root must be an object")
        version = document.get("schema_version", 0)
        if type(version) is not int:
            raise HostConfigError("schema_version must be an integer")
        if version == 0:
            legacy = {key: value for key, value in document.items() if key != "schema_version"}
            document = self._migrate_v0(legacy, defaults)
            values = {key: document[key] for key in _CONFIG_FIELDS}
            self._validate_values(values)
            try:
                HostConfig(data_dir=defaults.data_dir, **values)
            except (TypeError, ValueError) as exc:
                raise HostConfigError("legacy configuration values are invalid") from exc
            self.save_config_document(document)
        elif version != CURRENT_SCHEMA_VERSION:
            raise HostConfigError(f"unsupported configuration schema version: {version}")
        unknown = set(document) - (_CONFIG_FIELDS | {"schema_version"})
        missing = _CONFIG_FIELDS - set(document)
        if unknown or missing:
            raise HostConfigError(
                f"invalid configuration fields (unknown={sorted(unknown)}, missing={sorted(missing)})"
            )
        values = {key: document[key] for key in _CONFIG_FIELDS}
        self._validate_values(values)
        try:
            return HostConfig(data_dir=defaults.data_dir, **values)
        except (TypeError, ValueError) as exc:
            raise HostConfigError("configuration values are invalid") from exc

    def save(self, config: HostConfig) -> None:
        document = {
            "schema_version": CURRENT_SCHEMA_VERSION,
            "ollama_base_url": config.ollama_base_url,
            "provider_timeout": config.provider_timeout,
            "max_history_messages": config.max_history_messages,
            "max_concurrent_chats": config.max_concurrent_chats,
            "stream_queue_capacity": config.stream_queue_capacity,
            "shutdown_timeout": config.shutdown_timeout,
        }
        values = {key: document[key] for key in _CONFIG_FIELDS}
        self._validate_values(values)
        try:
            HostConfig(data_dir=config.data_dir, **values)
        except (TypeError, ValueError) as exc:
            raise HostConfigError("configuration values are invalid") from exc
        self.save_config_document(document)

    def save_config_document(self, document: dict[str, Any]) -> None:
        """Atomically replace the JSON file; used by migrations and tests."""
        path = Path(self.path)
        path.parent.mkdir(parents=True, exist_ok=True)
        encoded = (json.dumps(document, ensure_ascii=False, indent=2, allow_nan=False) + "\n").encode("utf-8")
        if len(encoded) > MAX_CONFIG_BYTES:
            raise HostConfigError("configuration file exceeds the size limit")
        temp_name: str | None = None
        try:
            with tempfile.NamedTemporaryFile(
                mode="wb", prefix=f".{path.name}.", suffix=".tmp",
                dir=path.parent, delete=False,
            ) as temporary:
                temp_name = temporary.name
                temporary.write(encoded)
                temporary.flush()
                os.fsync(temporary.fileno())
            os.replace(temp_name, path)
            temp_name = None
            if os.name == "posix":
                directory_fd = os.open(path.parent, os.O_RDONLY)
                try:
                    os.fsync(directory_fd)
                finally:
                    os.close(directory_fd)
        except OSError as exc:
            raise HostConfigError("could not atomically save configuration") from exc
        finally:
            if temp_name is not None:
                try:
                    os.unlink(temp_name)
                except OSError:
                    pass

    @staticmethod
    def _migrate_v0(document: dict[str, Any], defaults: HostConfig) -> dict[str, Any]:
        allowed = {"ollama_base_url", "provider_timeout", "max_history_messages"}
        unknown = set(document) - allowed
        if unknown:
            raise HostConfigError(f"unknown legacy configuration fields: {sorted(unknown)}")
        return {
            "schema_version": CURRENT_SCHEMA_VERSION,
            "ollama_base_url": document.get("ollama_base_url", defaults.ollama_base_url),
            "provider_timeout": document.get("provider_timeout", defaults.provider_timeout),
            "max_history_messages": document.get("max_history_messages", defaults.max_history_messages),
            "max_concurrent_chats": defaults.max_concurrent_chats,
            "stream_queue_capacity": defaults.stream_queue_capacity,
            "shutdown_timeout": defaults.shutdown_timeout,
        }

    @staticmethod
    def _validate_values(values: dict[str, Any]) -> None:
        url = values["ollama_base_url"]
        if not isinstance(url, str):
            raise HostConfigError("ollama_base_url must be a string")
        try:
            parsed = urlsplit(url)
            port = parsed.port
        except ValueError as exc:
            raise HostConfigError("ollama_base_url has an invalid authority") from exc
        if (
            parsed.scheme != "http"
            or parsed.hostname not in {"127.0.0.1", "localhost", "::1"}
            or parsed.username or parsed.password or parsed.query or parsed.fragment
            or parsed.path not in {"", "/"}
            or (port is not None and not 1 <= port <= 65535)
        ):
            raise HostConfigError("ollama_base_url must be a loopback origin without credentials or paths")
        for key in ("provider_timeout", "shutdown_timeout"):
            value = values[key]
            if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
                raise HostConfigError(f"{key} must be a finite number")
        for key in ("max_history_messages", "max_concurrent_chats", "stream_queue_capacity"):
            if type(values[key]) is not int:
                raise HostConfigError(f"{key} must be an integer")
