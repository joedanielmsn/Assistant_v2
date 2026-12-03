"""Host-owned inference profiles and strict Ollama option validation.

Profiles describe resource/inference policy, not a particular model. The host
never downloads a model or assumes that a preferred model is installed.
"""
from __future__ import annotations

import math
import threading
from dataclasses import asdict, dataclass
from typing import Any, Mapping


class ModelProfileError(ValueError):
    """A profile or inference option is invalid."""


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


class ModelProfileManager:
    """Thread-safe active profile registry; model identity remains caller-owned."""

    def __init__(self, initial_profile: str = "focused") -> None:
        self._profiles = {profile.profile_id: profile for profile in _PROFILES}
        self._lock = threading.RLock()
        self._active_profile = initial_profile
        if initial_profile not in self._profiles:
            raise ModelProfileError("unknown initial model profile")

    def list_profiles(self) -> tuple[dict[str, Any], ...]:
        with self._lock:
            return tuple(
                {**asdict(profile), "active": profile_id == self._active_profile}
                for profile_id, profile in self._profiles.items()
            )

    def get_active(self) -> ModelProfile:
        with self._lock:
            return self._profiles[self._active_profile]

    def select(self, profile_id: str) -> dict[str, Any]:
        if not isinstance(profile_id, str) or profile_id not in self._profiles:
            raise ModelProfileError("unknown model profile")
        with self._lock:
            self._active_profile = profile_id
            profile = self._profiles[profile_id]
            return {**asdict(profile), "active": True}

    def resolve_options(
        self, profile_id: str, overrides: Mapping[str, Any] | None = None
    ) -> dict[str, int | float]:
        if profile_id not in self._profiles:
            raise ModelProfileError("unknown model profile")
        supplied = validate_inference_options(overrides or {})
        defaults = dict(self._profiles[profile_id].defaults)
        defaults.update(supplied)
        return validate_inference_options(defaults)
