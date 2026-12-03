"""Conversation-aware orchestration over an Ollama-compatible chat client.

The service is synchronous by design. Desktop hosts must run iteration on a
worker thread, never on the UI/event-loop thread.
"""

from __future__ import annotations

import threading
from collections.abc import Iterator, Mapping
from typing import Any

from hlna.providers.ollama import ChatEvent, ChatMessage, OllamaClient
from hlna.storage.conversations import SQLiteConversationStore


class ChatServiceError(RuntimeError):
    """The provider stream ended without a completion event."""


class ChatService:
    """Coordinates persisted conversation history and provider streaming."""

    def __init__(
        self,
        client: OllamaClient,
        conversations: SQLiteConversationStore,
        *,
        max_history_messages: int = 500,
    ) -> None:
        if not 1 <= max_history_messages <= 5000:
            raise ValueError("max_history_messages must be between 1 and 5000")
        self._client = client
        self._conversations = conversations
        self._max_history_messages = max_history_messages
        # Fixed lock striping bounds memory while serializing turns for the
        # same conversation within this service instance.
        self._turn_locks = tuple(threading.Lock() for _ in range(64))

    def stream_reply(
        self,
        conversation_id: str,
        user_content: str,
        model: str,
        *,
        system_prompt: str | None = None,
        options: Mapping[str, Any] | None = None,
        keep_alive: str | int | None = None,
    ) -> Iterator[ChatEvent]:
        """Persist a user turn, stream provider deltas, then persist the reply.

        Closing this iterator closes the provider response. The user message
        remains in history, but an interrupted/failed partial assistant reply
        is not committed as a completed message.
        """
        if not isinstance(conversation_id, str) or not conversation_id.strip():
            raise ValueError("conversation_id must be a non-empty string")
        if not isinstance(user_content, str) or not user_content.strip():
            raise ValueError("user_content must be a non-empty string")
        if not isinstance(model, str) or not model.strip():
            raise ValueError("model must be a non-empty string")
        if system_prompt is not None and not isinstance(system_prompt, str):
            raise TypeError("system_prompt must be a string or None")

        lock = self._turn_locks[hash(conversation_id) % len(self._turn_locks)]
        final_event: ChatEvent | None = None
        with lock:
            self._conversations.append_message(
                conversation_id, "user", user_content
            )
            history = self._conversations.get_messages(
                conversation_id, limit=self._max_history_messages
            )
            messages: list[ChatMessage] = []
            if system_prompt:
                messages.append(ChatMessage("system", system_prompt))
            messages.extend(ChatMessage(item.role, item.content) for item in history)

            stream = self._client.chat_stream(
                model,
                messages,
                options=options,
                keep_alive=keep_alive,
            )
            response_parts: list[str] = []
            completed = False
            try:
                for event in stream:
                    if not isinstance(event, ChatEvent):
                        raise ChatServiceError("provider returned an invalid chat event")
                    if event.content:
                        response_parts.append(event.content)
                    if event.done:
                        if response_parts:
                            self._conversations.append_message(
                                conversation_id, "assistant", "".join(response_parts)
                            )
                        completed = True
                        final_event = event
                        break
                    yield event
                if not completed:
                    raise ChatServiceError(
                        "provider stream ended without a completion event"
                    )
            finally:
                stream.close()

        # Deliver completion only after the stream is closed and the per-turn
        # lock is released, so a consumer stopping at done cannot strand either.
        if final_event is not None:
            yield final_event
