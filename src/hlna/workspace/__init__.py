"""User-granted, read-only workspace folders for HLNA."""

from .grants import (
    MAX_ROOTS,
    WorkspaceGrantError,
    WorkspaceGrants,
    WorkspaceRoot,
)

__all__ = [
    "MAX_ROOTS",
    "WorkspaceGrantError",
    "WorkspaceGrants",
    "WorkspaceRoot",
]
