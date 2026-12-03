"""Trusted host composition root for HLNA's first local runtime.

The host owns storage, audit, policy, provider and capability lifetimes. It
exposes a deliberately small facade; UI integrations must consume chat streams
on a worker thread because the Ollama adapter performs blocking socket reads.
"""

from __future__ import annotations

import threading
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterator, Mapping

from hlna.chat import ChatService
from hlna.providers import ChatEvent, ModelSummary, OllamaClient, VersionInfo
from hlna.security import (
    CapabilityBroker, Effect, PolicyEngine, PolicyRule, Risk, SQLiteAuditSink,
)
from hlna.storage import Conversation, Message, SQLiteConversationStore
from hlna.tools import CalculatorCapability


@dataclass(frozen=True, slots=True)
class HostConfig:
    data_dir: Path | str
    ollama_base_url: str = "http://127.0.0.1:11434"
    provider_timeout: float = 30.0
    max_history_messages: int = 500

    def __post_init__(self) -> None:
        if self.provider_timeout <= 0:
            raise ValueError("provider_timeout must be positive")
        if not 1 <= self.max_history_messages <= 5000:
            raise ValueError("max_history_messages must be between 1 and 5000")


class HostRuntime:
    """Application facade and owner of all first-slice runtime resources."""

    def __init__(
        self,
        config: HostConfig,
        *,
        policy: PolicyEngine | None = None,
        client: OllamaClient | None = None,
    ) -> None:
        self.config = config
        self.data_dir = Path(config.data_dir).expanduser().resolve()
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self._lock = threading.RLock()
        self._closed = False
        self.conversations = SQLiteConversationStore(
            self.data_dir / "conversations.sqlite3"
        )
        try:
            self.audit = SQLiteAuditSink(self.data_dir / "capability-audit.sqlite3")
            self.client = client or OllamaClient(
                config.ollama_base_url, timeout=config.provider_timeout
            )
        except Exception:
            self.conversations.close()
            if hasattr(self, "audit"):
                self.audit.close()
            raise
        self.policy = policy or PolicyEngine(
            [
                PolicyRule(
                    "calculator",
                    "evaluate",
                    Effect.ALLOW,
                    Risk.READ,
                    "Pure bounded arithmetic is allowed by the local host policy.",
                )
            ]
        )
        self.broker = CapabilityBroker(self.policy, self.audit)
        self.calculator = CalculatorCapability(self.broker)
        self.chat = ChatService(
            self.client,
            self.conversations,
            max_history_messages=config.max_history_messages,
        )

    def health(self) -> VersionInfo:
        self._ensure_open()
        return self.client.version()

    def list_models(self) -> tuple[ModelSummary, ...]:
        self._ensure_open()
        return self.client.list_models()

    def create_conversation(self, *, title: str | None = None) -> Conversation:
        self._ensure_open()
        return self.conversations.create_conversation(title=title)

    def list_conversations(self, *, limit: int = 50) -> tuple[Conversation, ...]:
        self._ensure_open()
        return self.conversations.list_conversations(limit=limit)

    def get_messages(self, conversation_id: str, *, limit: int = 500) -> tuple[Message, ...]:
        self._ensure_open()
        return self.conversations.get_messages(conversation_id, limit=limit)

    def stream_reply(
        self,
        conversation_id: str,
        content: str,
        model: str,
        *,
        system_prompt: str | None = None,
        options: Mapping[str, Any] | None = None,
        keep_alive: str | int | None = None,
    ) -> Iterator[ChatEvent]:
        """Return a blocking stream; iterate it from a host-managed worker thread."""
        self._ensure_open()
        return self.chat.stream_reply(
            conversation_id,
            content,
            model,
            system_prompt=system_prompt,
            options=options,
            keep_alive=keep_alive,
        )

    def evaluate(self, expression: str) -> float | int:
        self._ensure_open()
        return self.calculator.evaluate(expression)

    def close(self) -> None:
        with self._lock:
            if self._closed:
                return
            self.conversations.close()
            self.audit.close()
            self._closed = True

    def _ensure_open(self) -> None:
        with self._lock:
            if self._closed:
                raise RuntimeError("HLNA host is closed")

    def __enter__(self) -> "HostRuntime":
        self._ensure_open()
        return self

    def __exit__(self, *_: Any) -> None:
        self.close()
