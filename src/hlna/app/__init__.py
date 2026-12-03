"""Application-facing host composition, contracts and facade."""

from .config import HostConfigError, HostConfigStore
from .contracts import AppEvent, ChatCancelRequest, ChatStartRequest
from .host import HostConfig, HostRuntime
from .model_profiles import ModelProfile, ModelProfileError, ModelProfileManager
from .ipc import IpcCommandRouter, IpcProtocolError
from .streaming import (
    BackgroundChatRunner,
    ChatStreamCapacityError,
    ChatStreamClosedError,
    ChatStreamHandle,
)

__all__ = [
    "AppEvent",
    "BackgroundChatRunner",
    "ChatCancelRequest",
    "ChatStartRequest",
    "ChatStreamCapacityError",
    "ChatStreamClosedError",
    "ChatStreamHandle",
    "HostConfig",
    "ModelProfile",
    "ModelProfileError",
    "ModelProfileManager",
    "HostConfigError",
    "HostConfigStore",
    "HostRuntime",
    "IpcCommandRouter",
    "IpcProtocolError",
]
