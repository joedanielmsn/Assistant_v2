"""HLNA-owned local model provider adapters."""

from .ollama import (
    ChatEvent,
    ChatMessage,
    ChatToolCall,
    ModelSummary,
    OllamaClient,
    OllamaError,
    OllamaProtocolError,
    OllamaServiceError,
    OllamaTransportError,
    VersionInfo,
)

__all__ = [
    "ChatEvent",
    "ChatMessage",
    "ChatToolCall",
    "ModelSummary",
    "OllamaClient",
    "OllamaError",
    "OllamaProtocolError",
    "OllamaServiceError",
    "OllamaTransportError",
    "VersionInfo",
]
