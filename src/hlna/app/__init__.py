"""Application-facing host composition and facade."""

from .contracts import AppEvent, ChatCancelRequest, ChatStartRequest
from .host import HostConfig, HostRuntime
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
    "HostRuntime",
]
