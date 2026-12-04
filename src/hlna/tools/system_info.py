"""Read-only, data-minimized system information capability.

Answers "what am I running on" without learning anything about the person using
it. Deliberately excluded: usernames, hostnames, machine or serial identifiers,
network addresses, environment values, process inventories, installed software
and filesystem paths. Collection uses the Python standard library only — no
shell, PowerShell, subprocess, file reads or network calls.
"""

from __future__ import annotations

import os
import platform

from hlna.security import Effect, Risk
from hlna.tools.registry import ToolSpec

MAX_FIELD_CHARS = 64
ALLOWED_FIELDS = (
    "os_family",
    "os_release",
    "os_version",
    "architecture",
    "python_version",
    "implementation",
    "logical_cpus",
)


def _clean(value: object) -> str | None:
    if not isinstance(value, str):
        return None
    text = "".join(char for char in value if char.isprintable()).strip()
    return text[:MAX_FIELD_CHARS] or None


def collect_system_information() -> dict[str, object]:
    """Return only the allowlisted, non-identifying platform facts."""
    details: dict[str, object] = {}
    for key, value in (
        ("os_family", platform.system()),
        ("os_release", platform.release()),
        ("os_version", platform.version()),
        ("architecture", platform.machine()),
        ("python_version", platform.python_version()),
        ("implementation", platform.python_implementation()),
    ):
        cleaned = _clean(value)
        if cleaned is not None:
            details[key] = cleaned
    cpu_count = os.cpu_count()
    if isinstance(cpu_count, int) and cpu_count > 0:
        details["logical_cpus"] = cpu_count
    return {key: value for key, value in details.items() if key in ALLOWED_FIELDS}


SYSTEM_INFORMATION_TOOL_SPEC = ToolSpec(
    tool_id="system_information",
    operation="read",
    function_name="system_information_read",
    description=(
        "Read coarse, non-identifying facts about this computer: OS family and "
        "version, architecture, logical CPU count and the assistant's own Python "
        "runtime. It never returns usernames, hostnames, identifiers, network "
        "addresses, environment values, processes, installed software or paths."
    ),
    parameters={
        "type": "object",
        "properties": {},
        "required": [],
        "additionalProperties": False,
    },
    risk=Risk.READ,
    effect=Effect.ALLOW,
    reason=(
        "Read-only, data-minimized platform facts are allowed by the local host "
        "policy; nothing identifying is collected."
    ),
    run=lambda _arguments: collect_system_information(),
)
