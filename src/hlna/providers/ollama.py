"""Small standard-library Ollama REST client for local chat and tool transport."""

from __future__ import annotations

import ipaddress
import json
import socket
from dataclasses import dataclass, field
from types import MappingProxyType
from typing import Any, Iterator, Mapping
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen


class OllamaError(RuntimeError):
    """Base error for Ollama adapter failures."""


class OllamaTransportError(OllamaError):
    """The local service could not be reached or the request timed out."""


class OllamaServiceError(OllamaError):
    """Ollama returned an unsuccessful HTTP response."""


class OllamaProtocolError(OllamaError):
    """Ollama returned malformed or unexpected data."""


@dataclass(frozen=True, slots=True)
class ChatMessage:
    role: str
    content: str
    tool_name: str | None = None
    tool_calls: tuple["ChatToolCall", ...] = ()

    def __post_init__(self) -> None:
        if self.role not in {"system", "user", "assistant", "tool"}:
            raise ValueError("role must be system, user, assistant or tool")
        if not isinstance(self.content, str):
            raise TypeError("message content must be a string")
        if self.role == "tool":
            if not isinstance(self.tool_name, str) or not self.tool_name:
                raise ValueError("tool messages require a tool_name")
        elif self.tool_name is not None:
            raise ValueError("tool_name is only valid for tool messages")
        calls = tuple(self.tool_calls)
        if calls and self.role != "assistant":
            raise ValueError("tool_calls are only valid for assistant messages")
        if not all(isinstance(call, ChatToolCall) for call in calls):
            raise TypeError("tool_calls must contain ChatToolCall values")
        object.__setattr__(self, "tool_calls", calls)


def _freeze_json(value: Any) -> Any:
    if isinstance(value, dict):
        return MappingProxyType({key: _freeze_json(item) for key, item in value.items()})
    if isinstance(value, list):
        return tuple(_freeze_json(item) for item in value)
    return value


def _plain_json(value: Any) -> Any:
    if isinstance(value, Mapping):
        return {key: _plain_json(item) for key, item in value.items()}
    if isinstance(value, tuple):
        return [_plain_json(item) for item in value]
    return value


@dataclass(frozen=True, slots=True)
class ChatToolCall:
    index: int
    name: str
    arguments: Mapping[str, Any]

    def __post_init__(self) -> None:
        if type(self.index) is not int or self.index < 0:
            raise ValueError("tool call index must be a non-negative integer")
        if not isinstance(self.name, str) or not self.name or len(self.name) > 128:
            raise ValueError("tool call name must be a non-empty string of at most 128 characters")
        if not isinstance(self.arguments, Mapping):
            raise TypeError("tool call arguments must be an object")
        try:
            frozen = _freeze_json(dict(self.arguments))
            json.dumps(_plain_json(frozen), allow_nan=False)
        except (TypeError, ValueError) as exc:
            raise ValueError("tool call arguments must contain finite JSON values") from exc
        object.__setattr__(self, "arguments", frozen)


@dataclass(frozen=True, slots=True)
class VersionInfo:
    version: str


@dataclass(frozen=True, slots=True)
class ModelSummary:
    name: str
    modified_at: str | None = None
    size: int | None = None
    digest: str | None = None


@dataclass(frozen=True, slots=True)
class ChatEvent:
    content: str = ""
    done: bool = False
    done_reason: str | None = None
    metadata: Mapping[str, Any] = field(default_factory=dict)
    tool_calls: tuple[ChatToolCall, ...] = ()


def _validate_base_url(base_url: str) -> str:
    parsed = urlsplit(base_url)
    if parsed.scheme != "http" or not parsed.hostname:
        raise ValueError("base_url must be an http URL on loopback")
    if parsed.username or parsed.password or parsed.query or parsed.fragment:
        raise ValueError("base_url must not contain credentials, query or fragment")
    host = parsed.hostname.lower()
    is_loopback = host == "localhost"
    if not is_loopback:
        try:
            is_loopback = ipaddress.ip_address(host).is_loopback
        except ValueError:
            is_loopback = False
    if not is_loopback:
        raise ValueError("remote Ollama hosts require a separately reviewed configuration")
    if parsed.path not in {"", "/"}:
        raise ValueError("base_url must be an origin without a path")
    return f"http://{parsed.netloc}"


def _decode_json(raw: bytes, context: str) -> dict[str, Any]:
    try:
        value = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise OllamaProtocolError(f"invalid JSON in {context}") from exc
    if not isinstance(value, dict):
        raise OllamaProtocolError(f"expected a JSON object in {context}")
    return value


class _ChatStream(Iterator[ChatEvent]):
    """Closeable, pull-based NDJSON reader; close() releases the HTTP response."""

    def __init__(self, response: Any) -> None:
        self._response = response
        self._closed = False
        self._finished = False

    def __iter__(self) -> "_ChatStream":
        return self

    def __next__(self) -> ChatEvent:
        if self._closed or self._finished:
            raise StopIteration
        while True:
            try:
                line = self._response.readline()
            except (OSError, socket.timeout) as exc:
                self.close()
                raise OllamaTransportError("error while reading Ollama stream") from exc
            if not line:
                self.close()
                raise OllamaProtocolError("Ollama stream ended without a done record")
            if not line.strip():
                continue
            try:
                payload = _decode_json(line, "chat stream")
            except OllamaProtocolError:
                self.close()
                raise
            message = payload.get("message", {})
            if not isinstance(message, dict):
                self.close()
                raise OllamaProtocolError("chat stream message must be an object")
            content = message.get("content", "")
            if not isinstance(content, str):
                self.close()
                raise OllamaProtocolError("chat stream content must be a string")
            raw_tool_calls = message.get("tool_calls", [])
            if not isinstance(raw_tool_calls, list):
                self.close()
                raise OllamaProtocolError("chat stream tool_calls must be an array")
            tool_calls: list[ChatToolCall] = []
            try:
                for position, raw_call in enumerate(raw_tool_calls):
                    if not isinstance(raw_call, dict):
                        raise ValueError("tool call must be an object")
                    function = raw_call.get("function")
                    if not isinstance(function, dict):
                        raise ValueError("tool call function must be an object")
                    name = function.get("name")
                    arguments = function.get("arguments", {})
                    index = function.get("index", position)
                    if not isinstance(name, str) or not isinstance(arguments, dict):
                        raise ValueError("tool call name and arguments are invalid")
                    tool_calls.append(ChatToolCall(index, name, arguments))
            except (TypeError, ValueError) as exc:
                self.close()
                raise OllamaProtocolError("chat stream contains an invalid tool call") from exc
            done = payload.get("done", False)
            if not isinstance(done, bool):
                self.close()
                raise OllamaProtocolError("chat stream done flag must be boolean")
            metadata = {
                key: payload[key]
                for key in (
                    "model", "created_at", "total_duration", "load_duration",
                    "prompt_eval_count", "prompt_eval_duration", "eval_count",
                    "eval_duration",
                )
                if key in payload
            }
            event = ChatEvent(
                content=content,
                done=done,
                done_reason=payload.get("done_reason"),
                metadata=metadata,
                tool_calls=tuple(tool_calls),
            )
            if done:
                self._finished = True
                self.close()
            return event

    def close(self) -> None:
        if not self._closed:
            self._closed = True
            self._response.close()

    def __enter__(self) -> "_ChatStream":
        return self

    def __exit__(self, *_: object) -> None:
        self.close()


class OllamaClient:
    """Loopback-only client for the small Ollama API surface HLNA currently needs."""

    def __init__(self, base_url: str = "http://127.0.0.1:11434", timeout: float = 30.0) -> None:
        if timeout <= 0:
            raise ValueError("timeout must be positive")
        self.base_url = _validate_base_url(base_url).rstrip("/")
        self.timeout = float(timeout)

    def _open(self, path: str, *, payload: Mapping[str, Any] | None = None) -> Any:
        body = None
        headers = {"Accept": "application/json"}
        method = "GET"
        if payload is not None:
            body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            headers["Content-Type"] = "application/json"
            method = "POST"
        request = Request(
            f"{self.base_url}{path}", data=body, headers=headers, method=method
        )
        try:
            return urlopen(request, timeout=self.timeout)
        except HTTPError as exc:
            try:
                detail = exc.read(4096).decode("utf-8", errors="replace")
            finally:
                exc.close()
            raise OllamaServiceError(
                f"Ollama returned HTTP {exc.code}: {detail[:1000]}"
            ) from exc
        except (URLError, TimeoutError, socket.timeout, OSError) as exc:
            raise OllamaTransportError("could not reach the configured Ollama service") from exc

    def version(self) -> VersionInfo:
        response = self._open("/api/version")
        try:
            data = _decode_json(response.read(), "version response")
        finally:
            response.close()
        version = data.get("version")
        if not isinstance(version, str) or not version:
            raise OllamaProtocolError("version response did not contain a version")
        return VersionInfo(version=version)

    def list_models(self) -> tuple[ModelSummary, ...]:
        response = self._open("/api/tags")
        try:
            data = _decode_json(response.read(), "model list response")
        finally:
            response.close()
        models = data.get("models")
        if not isinstance(models, list):
            raise OllamaProtocolError("model list response did not contain a models array")
        result: list[ModelSummary] = []
        for item in models:
            if not isinstance(item, dict) or not isinstance(item.get("name"), str):
                raise OllamaProtocolError("model list contains an invalid model entry")
            result.append(
                ModelSummary(
                    name=item["name"],
                    modified_at=item.get("modified_at"),
                    size=item.get("size"),
                    digest=item.get("digest"),
                )
            )
        return tuple(result)

    def unload_model(self, model: str) -> None:
        """Ask Ollama to release one model; this never pulls or modifies model files."""
        if (
            not isinstance(model, str) or not model.strip()
            or len(model) > 256 or any(ord(char) < 32 for char in model)
        ):
            raise ValueError("model must be a valid model name")
        response = self._open(
            "/api/generate",
            payload={"model": model, "prompt": "", "stream": False, "keep_alive": 0},
        )
        try:
            data = _decode_json(response.read(), "model unload response")
        finally:
            response.close()
        if data.get("done") is not True:
            raise OllamaProtocolError("Ollama did not confirm model unload")

    def chat_stream(
        self,
        model: str,
        messages: tuple[ChatMessage, ...] | list[ChatMessage],
        *,
        options: Mapping[str, Any] | None = None,
        keep_alive: str | int | None = None,
        think: bool = False,
        tools: tuple[Mapping[str, Any], ...] | list[Mapping[str, Any]] | None = None,
    ) -> _ChatStream:
        if not model or not isinstance(model, str):
            raise ValueError("model must be a non-empty string")
        if not messages:
            raise ValueError("at least one chat message is required")
        if not all(isinstance(message, ChatMessage) for message in messages):
            raise TypeError("messages must contain ChatMessage values")
        if type(think) is not bool:
            raise TypeError("think must be a boolean")
        if tools is not None and not all(isinstance(tool, Mapping) for tool in tools):
            raise TypeError("tools must contain object definitions")
        payload: dict[str, Any] = {
            "model": model,
            "messages": [
                {
                    **{"role": message.role, "content": message.content},
                    **({"tool_name": message.tool_name} if message.tool_name is not None else {}),
                    **(
                        {
                            "tool_calls": [
                                {
                                    "type": "function",
                                    "function": {
                                        "index": call.index,
                                        "name": call.name,
                                        "arguments": _plain_json(call.arguments),
                                    },
                                }
                                for call in message.tool_calls
                            ]
                        }
                        if message.tool_calls else {}
                    ),
                }
                for message in messages
            ],
            "stream": True,
            "think": think,
        }
        if options is not None:
            payload["options"] = dict(options)
        if keep_alive is not None:
            payload["keep_alive"] = keep_alive
        if tools is not None:
            payload["tools"] = [_plain_json(tool) for tool in tools]
        return _ChatStream(self._open("/api/chat", payload=payload))
