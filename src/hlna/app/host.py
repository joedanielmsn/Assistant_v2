"""Trusted host composition root for HLNA's first local runtime."""

from __future__ import annotations

import math
import threading
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from hlna.app.contracts import ChatCancelRequest, ChatStartRequest
from hlna.app.streaming import BackgroundChatRunner, ChatStreamHandle
from hlna.app.model_profiles import ModelProfileManager
from hlna.chat import ChatService
from hlna.memory import Memory, SQLiteMemoryStore
from hlna.providers import ModelSummary, OllamaClient, VersionInfo
from hlna.security import CapabilityBroker, PolicyEngine, SQLiteAuditSink
from hlna.skills import active_skill_instructions
from hlna.storage import Conversation, Message, SQLiteConversationStore
from hlna.tools import (
    CALCULATOR_TOOL_SPEC,
    SYSTEM_INFORMATION_TOOL_SPEC,
    CalculatorCapability,
    ToolRegistry,
    workspace_tool_specs,
)
from hlna.workspace import WorkspaceGrantError, WorkspaceGrants, WorkspaceRoot


@dataclass(frozen=True, slots=True)
class HostConfig:
    data_dir: Path | str
    ollama_base_url: str = "http://127.0.0.1:11434"
    provider_timeout: float = 30.0
    max_history_messages: int = 500
    max_concurrent_chats: int = 2
    stream_queue_capacity: int = 64
    shutdown_timeout: float = 5.0

    def __post_init__(self) -> None:
        if isinstance(self.provider_timeout, bool) or not isinstance(self.provider_timeout, (int, float)) or not math.isfinite(self.provider_timeout) or self.provider_timeout <= 0:
            raise ValueError("provider_timeout must be positive")
        if type(self.max_history_messages) is not int or not 1 <= self.max_history_messages <= 5000:
            raise ValueError("max_history_messages must be an integer between 1 and 5000")
        if type(self.max_concurrent_chats) is not int or not 1 <= self.max_concurrent_chats <= 16:
            raise ValueError("max_concurrent_chats must be an integer between 1 and 16")
        if type(self.stream_queue_capacity) is not int or not 1 <= self.stream_queue_capacity <= 4096:
            raise ValueError("stream_queue_capacity must be an integer between 1 and 4096")
        if isinstance(self.shutdown_timeout, bool) or not isinstance(self.shutdown_timeout, (int, float)) or not math.isfinite(self.shutdown_timeout) or self.shutdown_timeout < 0:
            raise ValueError("shutdown_timeout must be a non-negative number")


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
        self._resource_lock = threading.Lock()
        self._closed = False
        self._resources_closed = False
        # Validate persisted profile state before opening long-lived database resources.
        self.model_profiles = ModelProfileManager(state_path=self.data_dir / "model-profiles.json")
        # Only unload models that this host has actually started; Ollama may be shared.
        self._managed_models: set[str] = set()
        self.conversations = SQLiteConversationStore(self.data_dir / "conversations.sqlite3")
        try:
            self.workspaces = WorkspaceGrants(self.data_dir / "workspace-roots.json")
            self.memory = SQLiteMemoryStore(self.data_dir / "memory.sqlite3")
            self.audit = SQLiteAuditSink(self.data_dir / "capability-audit.sqlite3")
            self.client = client or OllamaClient(
                config.ollama_base_url, timeout=config.provider_timeout
            )
        except Exception:
            self.conversations.close()
            if hasattr(self, "memory"):
                self.memory.close()
            if hasattr(self, "audit"):
                self.audit.close()
            raise
        # One declaration per capability drives the tool schema, the exact
        # default-deny policy rule and the brokered handler.
        default_specs = (
            CALCULATOR_TOOL_SPEC,
            SYSTEM_INFORMATION_TOOL_SPEC,
            *workspace_tool_specs(self.workspaces),
        )
        self.policy = policy or PolicyEngine(
            [spec.policy_rule() for spec in default_specs]
        )
        self.broker = CapabilityBroker(self.policy, self.audit)
        self.tools = ToolRegistry(self.broker, default_specs)
        self.calculator = CalculatorCapability(self.broker)
        self.chat = ChatService(
            self.client, self.conversations,
            max_history_messages=config.max_history_messages,
            tools=self.tools,
            memory=self.memory,
        )
        self._workers = BackgroundChatRunner(
            max_concurrent=config.max_concurrent_chats,
            queue_capacity=config.stream_queue_capacity,
            on_idle=self._close_resources,
        )

    @classmethod
    def from_settings(
        cls,
        data_dir: Path | str,
        settings_path: Path | str,
        *,
        policy: PolicyEngine | None = None,
        client: OllamaClient | None = None,
        **defaults: Any,
    ) -> "HostRuntime":
        """Load non-secret preferences, keeping the data path host-controlled."""
        from hlna.app.config import HostConfigStore

        base = HostConfig(data_dir=data_dir, **defaults)
        config = HostConfigStore(settings_path).load(base)
        return cls(config, policy=policy, client=client)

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

    def start_chat(self, request: ChatStartRequest) -> ChatStreamHandle:
        self._ensure_open()
        if not isinstance(request, ChatStartRequest):
            raise TypeError("request must be a ChatStartRequest")
        active_skill_instructions(request.skill_ids)
        with self._lock:
            self._ensure_open()
            profile = self.model_profiles.get_active()
            profile_id = profile.profile_id
            assigned_model = self.model_profiles.get_assigned_model(profile_id)
            selected_model = request.model
            if assigned_model is not None:
                installed = {item.name for item in self.client.list_models()}
                if assigned_model not in installed:
                    raise ValueError(
                        f"model assigned to the {profile_id} profile is not installed: {assigned_model}"
                    )
                selected_model = assigned_model
            options = self.model_profiles.resolve_options(profile_id, request.to_dict()["options"])
            handle = self._workers.submit(
                request.conversation_id,
                lambda: self.chat.stream_reply(
                    request.conversation_id, request.content, selected_model,
                    skill_ids=request.skill_ids,
                    system_prompt=request.system_prompt, options=options,
                    keep_alive=request.keep_alive,
                ),
            )
            self._managed_models.add(selected_model)
            return handle

    def list_model_profiles(self) -> tuple[dict[str, Any], ...]:
        self._ensure_open()
        return self.model_profiles.list_profiles()

    def select_model_profile(self, profile_id: str) -> dict[str, Any]:
        with self._lock:
            self._ensure_open()
            if self._workers.active_count:
                raise RuntimeError("cannot switch model profile while chat streams are active")
            previous_profile = self.model_profiles.get_active_id()
            next_model = self.model_profiles.get_assigned_model(profile_id)
            if profile_id != previous_profile:
                self._unload_managed_models(except_model=next_model)
            return self.model_profiles.select(profile_id)

    def assign_profile_model(self, profile_id: str, model_name: str) -> dict[str, Any]:
        with self._lock:
            self._ensure_open()
            if self._workers.active_count:
                raise RuntimeError("cannot change profile models while chat streams are active")
            installed = {item.name for item in self.client.list_models()}
            if model_name not in installed:
                raise ValueError(f"model is not installed in Ollama: {model_name}")
            previous_model = self.model_profiles.get_assigned_model(profile_id)
            if profile_id == self.model_profiles.get_active_id() and previous_model != model_name:
                self._unload_managed_models(except_model=model_name)
            return self.model_profiles.assign_model(profile_id, model_name)

    def _unload_managed_models(self, *, except_model: str | None = None) -> None:
        """Release only models started by this host, never unrelated Ollama sessions."""
        managed_to_release = self._managed_models - ({except_model} if except_model else set())
        if not managed_to_release:
            return
        installed = {item.name for item in self.client.list_models()}
        for model_name in tuple(managed_to_release):
            if model_name in installed:
                self.client.unload_model(model_name)
            self._managed_models.discard(model_name)

    def list_workspaces(self) -> tuple[WorkspaceRoot, ...]:
        self._ensure_open()
        return self.workspaces.list()

    def add_workspace(self, path: str, *, label: str | None = None) -> WorkspaceRoot:
        self._ensure_open()
        return self.workspaces.add(path, label=label)

    def remove_workspace(self, root_id: str) -> bool:
        self._ensure_open()
        return self.workspaces.remove(root_id)

    def list_capabilities(self) -> list[dict[str, Any]]:
        """Read-only view of the tools the broker will enforce rules for."""
        self._ensure_open()
        return self.tools.describe()

    def list_activity(self, *, limit: int = 50) -> tuple[Any, ...]:
        """Newest-first capability decisions; arguments and secrets are never stored."""
        self._ensure_open()
        return self.audit.recent(limit=limit)

    def cancel_chat(self, request: str | ChatCancelRequest) -> bool:
        self._ensure_open()
        stream_id = request.stream_id if isinstance(request, ChatCancelRequest) else request
        if not isinstance(stream_id, str) or not stream_id.strip():
            raise ValueError("stream_id must be a non-empty string")
        return self._workers.cancel(stream_id)

    def evaluate(self, expression: str) -> float | int:
        self._ensure_open()
        return self.calculator.evaluate(expression)

    def add_memory(
        self, *, content: str, kind: str = "fact", tags: object = ()
    ) -> Memory:
        self._ensure_open()
        return self.memory.add(content, kind=kind, tags=tags)

    def list_memories(
        self, *, kind: str | None = None, limit: int = 100
    ) -> tuple[Memory, ...]:
        self._ensure_open()
        return self.memory.list(kind=kind, limit=limit)

    def search_memories(
        self, *, query: str, limit: int = 5, kind: str | None = None
    ) -> tuple[Memory, ...]:
        self._ensure_open()
        return self.memory.search(query, limit=limit, kind=kind)

    def update_memory(
        self,
        memory_id: str,
        *,
        content: str | None = None,
        kind: str | None = None,
        tags: object = None,
    ) -> Memory:
        self._ensure_open()
        return self.memory.update(memory_id, content=content, kind=kind, tags=tags)

    def delete_memory(self, memory_id: str) -> bool:
        self._ensure_open()
        return self.memory.delete(memory_id)

    def clear_memories(self, *, kind: str | None = None) -> int:
        self._ensure_open()
        return self.memory.clear(kind=kind)

    def close(self) -> bool:
        """Stop accepting work and defer DB close if a provider read is blocked."""
        with self._lock:
            if self._closed:
                return self._resources_closed
            self._closed = True
        idle = self._workers.shutdown(wait_timeout=self.config.shutdown_timeout)
        if idle:
            self._close_resources()
        return idle

    def _close_resources(self) -> None:
        with self._resource_lock:
            if self._resources_closed:
                return
            self.conversations.close()
            self.memory.close()
            self.audit.close()
            self._resources_closed = True

    def _ensure_open(self) -> None:
        with self._lock:
            if self._closed:
                raise RuntimeError("HLNA host is closed")

    def __enter__(self) -> "HostRuntime":
        self._ensure_open()
        return self

    def __exit__(self, *_: Any) -> None:
        self.close()
