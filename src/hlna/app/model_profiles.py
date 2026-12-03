"""Host-owned inference profiles, persistence and strict option validation."""
from __future__ import annotations

import json
import math
import os
import tempfile
import threading
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Mapping


class ModelProfileError(ValueError):
    """A profile, model assignment or inference option is invalid."""


@dataclass(frozen=True, slots=True)
class ModelProfile:
    profile_id: str
    label: str
    description: str
    defaults: Mapping[str, int | float]


_PROFILES = (
    ModelProfile(
        "focused", "Focused",
        "Higher context allowance for normal assistant work.",
        {"num_ctx": 32768, "num_predict": 1024, "temperature": 0.7},
    ),
    ModelProfile(
        "gaming", "Gaming",
        "Smaller context and output budgets to reduce resource pressure.",
        {"num_ctx": 16384, "num_predict": 512, "temperature": 0.7},
    ),
)
_OPTION_RANGES: dict[str, tuple[type, float, float]] = {
    "num_ctx": (int, 2048, 131072),
    "num_predict": (int, 1, 8192),
    "temperature": ((int, float), 0.0, 2.0),
    "top_p": ((int, float), 0.0, 1.0),
    "top_k": (int, 1, 200),
    "repeat_penalty": ((int, float), 0.5, 2.0),
    "seed": (int, 0, 2147483647),
}
_STATE_VERSION = 1
_MAX_STATE_BYTES = 16 * 1024


def validate_inference_options(options: Mapping[str, Any]) -> dict[str, int | float]:
    """Return a plain validated options dict; reject unknown or unsafe values."""
    if not isinstance(options, Mapping):
        raise ModelProfileError("inference options must be an object")
    result: dict[str, int | float] = {}
    for key, value in options.items():
        if key not in _OPTION_RANGES:
            raise ModelProfileError(f"unsupported inference option: {key}")
        expected, minimum, maximum = _OPTION_RANGES[key]
        if isinstance(value, bool) or not isinstance(value, expected):
            raise ModelProfileError(f"{key} has an invalid value type")
        if isinstance(value, float) and not math.isfinite(value):
            raise ModelProfileError(f"{key} must be finite")
        if not minimum <= value <= maximum:
            raise ModelProfileError(f"{key} must be between {minimum:g} and {maximum:g}")
        if expected is int and type(value) is not int:
            raise ModelProfileError(f"{key} must be an integer")
        result[key] = value
    return result


def _unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate profile setting: {key}")
        result[key] = value
    return result


def _validate_model_name(model_name: str) -> str:
    if (
        not isinstance(model_name, str) or not model_name.strip()
        or len(model_name) > 256
        or any(ord(char) < 32 or ord(char) == 127 for char in model_name)
    ):
        raise ModelProfileError("model_name must be a valid installed model name")
    return model_name


class ModelProfileManager:
    """Thread-safe profile state persisted independently of conversation history."""

    def __init__(
        self, initial_profile: str = "focused", *, state_path: str | Path | None = None
    ) -> None:
        self._profiles = {profile.profile_id: profile for profile in _PROFILES}
        self._lock = threading.RLock()
        if initial_profile not in self._profiles:
            raise ModelProfileError("unknown initial model profile")
        self._state_path = Path(state_path).expanduser() if state_path is not None else None
        self._active_profile = initial_profile
        self._model_assignments: dict[str, str] = {}
        if self._state_path is not None and self._state_path.exists():
            self._load()
        elif self._state_path is not None:
            self._save()

    def _load(self) -> None:
        assert self._state_path is not None
        try:
            if self._state_path.stat().st_size > _MAX_STATE_BYTES:
                raise ModelProfileError("model profile settings exceed the size limit")
            document = json.loads(
                self._state_path.read_text(encoding="utf-8"),
                object_pairs_hook=_unique_object,
                parse_constant=lambda value: (_ for _ in ()).throw(ValueError(value)),
            )
        except ModelProfileError:
            raise
        except (OSError, UnicodeError, json.JSONDecodeError, ValueError) as exc:
            raise ModelProfileError("model profile settings are unreadable or invalid") from exc
        if not isinstance(document, dict) or set(document) != {
            "schema_version", "active_profile", "model_assignments"
        }:
            raise ModelProfileError("model profile settings contain invalid fields")
        if type(document["schema_version"]) is not int or document["schema_version"] != _STATE_VERSION:
            raise ModelProfileError("unsupported model profile settings version")
        active = document["active_profile"]
        assignments = document["model_assignments"]
        if not isinstance(active, str) or active not in self._profiles:
            raise ModelProfileError("persisted active model profile is unknown")
        if not isinstance(assignments, dict) or set(assignments) - set(self._profiles):
            raise ModelProfileError("persisted model assignments are invalid")
        validated = {key: _validate_model_name(value) for key, value in assignments.items()}
        self._active_profile = active
        self._model_assignments = validated

    def _save(self) -> None:
        if self._state_path is None:
            return
        document = {
            "schema_version": _STATE_VERSION,
            "active_profile": self._active_profile,
            "model_assignments": dict(self._model_assignments),
        }
        encoded = (json.dumps(document, ensure_ascii=False, indent=2, allow_nan=False) + "\n").encode("utf-8")
        if len(encoded) > _MAX_STATE_BYTES:
            raise ModelProfileError("model profile settings exceed the size limit")
        path = self._state_path
        path.parent.mkdir(parents=True, exist_ok=True)
        temporary_name: str | None = None
        try:
            with tempfile.NamedTemporaryFile(
                mode="wb", prefix=f".{path.name}.", suffix=".tmp",
                dir=path.parent, delete=False,
            ) as temporary:
                temporary_name = temporary.name
                temporary.write(encoded)
                temporary.flush()
                os.fsync(temporary.fileno())
            os.replace(temporary_name, path)
            temporary_name = None
        except OSError as exc:
            raise ModelProfileError("could not persist model profile settings") from exc
        finally:
            if temporary_name is not None:
                try:
                    os.unlink(temporary_name)
                except OSError:
                    pass

    def list_profiles(self) -> tuple[dict[str, Any], ...]:
        with self._lock:
            return tuple(
                {
                    **asdict(profile),
                    "active": profile_id == self._active_profile,
                    "assigned_model": self._model_assignments.get(profile_id),
                }
                for profile_id, profile in self._profiles.items()
            )

    def get_active(self) -> ModelProfile:
        with self._lock:
            return self._profiles[self._active_profile]

    def get_active_id(self) -> str:
        with self._lock:
            return self._active_profile

    def get_assigned_model(self, profile_id: str) -> str | None:
        with self._lock:
            if profile_id not in self._profiles:
                raise ModelProfileError("unknown model profile")
            return self._model_assignments.get(profile_id)

    def select(self, profile_id: str) -> dict[str, Any]:
        if not isinstance(profile_id, str) or profile_id not in self._profiles:
            raise ModelProfileError("unknown model profile")
        with self._lock:
            previous = self._active_profile
            self._active_profile = profile_id
            try:
                self._save()
            except Exception:
                self._active_profile = previous
                raise
            profile = self._profiles[profile_id]
            return {
                **asdict(profile), "active": True,
                "assigned_model": self._model_assignments.get(profile_id),
            }

    def assign_model(self, profile_id: str, model_name: str) -> dict[str, Any]:
        if not isinstance(profile_id, str) or profile_id not in self._profiles:
            raise ModelProfileError("unknown model profile")
        model = _validate_model_name(model_name)
        with self._lock:
            previous = self._model_assignments.get(profile_id)
            self._model_assignments[profile_id] = model
            try:
                self._save()
            except Exception:
                if previous is None:
                    self._model_assignments.pop(profile_id, None)
                else:
                    self._model_assignments[profile_id] = previous
                raise
            return {
                **asdict(self._profiles[profile_id]),
                "active": profile_id == self._active_profile,
                "assigned_model": model,
            }

    def resolve_options(
        self, profile_id: str, overrides: Mapping[str, Any] | None = None
    ) -> dict[str, int | float]:
        if profile_id not in self._profiles:
            raise ModelProfileError("unknown model profile")
        supplied = validate_inference_options(overrides or {})
        defaults = dict(self._profiles[profile_id].defaults)
        defaults.update(supplied)
        return validate_inference_options(defaults)
