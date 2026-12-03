"""Application-facing host composition, contracts and facade."""

from .config import HostConfigError, HostConfigStore
from .contracts import AppEvent, ChatCancelRequest, ChatStartRequest
from .host import HostConfig, HostRuntime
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
    "HostConfigError",
    "HostConfigStore",
    "HostRuntime",
    "IpcCommandRouter",
    "IpcProtocolError",
]
