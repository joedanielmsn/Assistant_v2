"""Strict transport-neutral JSON command router for the trusted desktop host."""

from __future__ import annotations

import json
import threading
from dataclasses import asdict
from typing import Any

from hlna.app.contracts import ChatCancelRequest, ChatStartRequest
from hlna.app.host import HostRuntime
from hlna.skills import list_skills, search_skills


MAX_REQUEST_BYTES = 1024 * 1024
MAX_RESPONSE_BYTES = 1024 * 1024
MAX_TEXT_BYTES = 64 * 1024
MAX_EVENT_WAIT_SECONDS = 25.0
MAX_RETAINED_STREAMS = 64


class IpcProtocolError(ValueError):
    """Malformed or unsupported IPC envelope."""


class IpcCommandRouter:
    """Allowlisted command dispatcher; transport authentication is external."""

    def __init__(self, host: HostRuntime) -> None:
        self._host = host
        self._streams: dict[str, Any] = {}
        self._stream_lock = threading.RLock()

    def dispatch_json(self, raw: str | bytes) -> str:
        if isinstance(raw, str):
            try:
                encoded = raw.encode("utf-8")
            except UnicodeEncodeError:
                return json.dumps(self._error(None, "invalid_request", "IPC request is not valid UTF-8 text"))
        elif isinstance(raw, bytes):
            encoded = raw
        else:
            raise TypeError("IPC request must be str or bytes")
        if len(encoded) > MAX_REQUEST_BYTES:
            response = self._error(None, "request_too_large", "IPC request exceeds the size limit")
        else:
            try:
                request = json.loads(
                    encoded.decode("utf-8"),
                    object_pairs_hook=self._unique_object,
                    parse_constant=self._reject_constant,
                )
                response = self.dispatch(request)
            except (UnicodeDecodeError, json.JSONDecodeError, IpcProtocolError, ValueError, TypeError, RecursionError) as exc:
                response = self._error(None, "invalid_request", str(exc)[:300])
        encoded_response = json.dumps(response, ensure_ascii=False, allow_nan=False)
        if len(encoded_response.encode("utf-8")) > MAX_RESPONSE_BYTES:
            request_id = response.get("request_id") if isinstance(response, dict) else None
            encoded_response = json.dumps(
                self._error(request_id, "response_too_large", "IPC response exceeds the size limit"),
                ensure_ascii=False,
                allow_nan=False,
            )
        return encoded_response

    def dispatch(self, request: Any) -> dict[str, Any]:
        if not isinstance(request, dict):
            raise IpcProtocolError("request must be a JSON object")
        if set(request) != {"contract_version", "request_id", "command", "payload"}:
            raise IpcProtocolError("request envelope contains missing or unknown fields")
        if type(request["contract_version"]) is not int or request["contract_version"] != 1:
            raise IpcProtocolError("unsupported IPC contract version")
        request_id = request["request_id"]
        if not isinstance(request_id, str) or not request_id or len(request_id) > 128:
            raise IpcProtocolError("request_id must be a non-empty string of at most 128 characters")
        command, payload = request["command"], request["payload"]
        if not isinstance(command, str) or not isinstance(payload, dict):
            raise IpcProtocolError("command must be a string and payload must be an object")
        try:
            result = self._execute(command, payload)
            return {"contract_version": 1, "request_id": request_id, "ok": True, "result": result}
        except TimeoutError:
            return self._error(request_id, "timeout", "No event became available before the requested timeout.")
        except StopIteration:
            return self._error(request_id, "stream_ended", "The stream's terminal event has already been consumed.")
        except (KeyError, LookupError) as exc:
            return self._error(request_id, "not_found", str(exc)[:300])
        except (ValueError, TypeError, PermissionError) as exc:
            return self._error(request_id, "invalid_operation", str(exc)[:300])
        except RuntimeError as exc:
            return self._error(request_id, "host_unavailable", str(exc)[:300])
        except Exception:
            return self._error(request_id, "internal_error", "The requested operation failed.")

    def _execute(self, command: str, payload: dict[str, Any]) -> Any:
        if command == "host.health":
            self._fields(payload, set())
            return asdict(self._host.health())
        if command == "models.list":
            self._fields(payload, set())
            return [asdict(item) for item in self._host.list_models()]
        if command == "profiles.list":
            self._fields(payload, set())
            return list(self._host.list_model_profiles())
        if command == "skills.list":
            self._fields(payload, set())
            return list_skills()
        if command == "skills.search":
            self._fields(payload, {"query"})
            return search_skills(self._required_text(payload, "query", 512))
        if command == "workspace.list":
            self._fields(payload, set())
            return [item.public_dict() for item in self._host.list_workspaces()]
        if command == "workspace.add":
            self._fields(payload, {"path", "label"})
            label = payload.get("label")
            if label is not None and (not isinstance(label, str) or not label.strip()):
                raise IpcProtocolError("label must be a non-empty string or omitted")
            return self._host.add_workspace(
                self._required_text(payload, "path", 1024), label=label
            ).public_dict()
        if command == "workspace.remove":
            self._fields(payload, {"root_id"})
            return {
                "removed": self._host.remove_workspace(
                    self._required_text(payload, "root_id", 128)
                )
            }
        if command == "permissions.list":
            self._fields(payload, set())
            return self._host.list_capabilities()
        if command == "activity.list":
            self._fields(payload, {"limit"})
            limit = payload.get("limit", 50)
            if type(limit) is not int:
                raise IpcProtocolError("limit must be an integer")
            return [
                {
                    "occurred_at": event.occurred_at,
                    "tool_id": event.tool_id,
                    "operation": event.operation,
                    "risk": event.risk,
                    "effect": event.effect,
                    "reason": event.reason,
                    "mission_id": event.mission_id,
                    "approved_by": event.approved_by,
                }
                for event in self._host.list_activity(limit=limit)
            ]
        if command == "memory.list":
            self._fields(payload, {"kind", "limit"})
            kind = payload.get("kind")
            if kind is not None and not isinstance(kind, str):
                raise IpcProtocolError("kind must be a string or omitted")
            limit = payload.get("limit", 100)
            if type(limit) is not int:
                raise IpcProtocolError("limit must be an integer")
            return [
                item.public_dict()
                for item in self._host.list_memories(kind=kind, limit=limit)
            ]
        if command == "memory.search":
            self._fields(payload, {"query", "limit", "kind"})
            kind = payload.get("kind")
            if kind is not None and not isinstance(kind, str):
                raise IpcProtocolError("kind must be a string or omitted")
            limit = payload.get("limit", 5)
            if type(limit) is not int:
                raise IpcProtocolError("limit must be an integer")
            return [
                item.public_dict()
                for item in self._host.search_memories(
                    query=self._required_text(payload, "query", 512),
                    limit=limit,
                    kind=kind,
                )
            ]
        if command == "memory.add":
            self._fields(payload, {"content", "kind", "tags"})
            kind = payload.get("kind", "fact")
            if not isinstance(kind, str):
                raise IpcProtocolError("kind must be a string")
            return self._host.add_memory(
                content=self._required_text(payload, "content", 4096),
                kind=kind,
                tags=self._tags(payload),
            ).public_dict()
        if command == "memory.update":
            self._fields(payload, {"memory_id", "content", "kind", "tags"})
            content = payload.get("content")
            if content is not None and (not isinstance(content, str) or not content.strip()):
                raise IpcProtocolError("content must be a non-empty string or omitted")
            kind = payload.get("kind")
            if kind is not None and not isinstance(kind, str):
                raise IpcProtocolError("kind must be a string or omitted")
            has_tags = "tags" in payload
            return self._host.update_memory(
                self._required_text(payload, "memory_id", 128),
                content=content,
                kind=kind,
                tags=self._tags(payload) if has_tags else None,
            ).public_dict()
        if command == "memory.delete":
            self._fields(payload, {"memory_id"})
            return {
                "deleted": self._host.delete_memory(
                    self._required_text(payload, "memory_id", 128)
                )
            }
        if command == "memory.clear":
            self._fields(payload, {"kind"})
            kind = payload.get("kind")
            if kind is not None and not isinstance(kind, str):
                raise IpcProtocolError("kind must be a string or omitted")
            return {"deleted": self._host.clear_memories(kind=kind)}
        if command == "profiles.select":
            self._fields(payload, {"profile_id"})
            return self._host.select_model_profile(
                self._required_text(payload, "profile_id", 32)
            )
        if command == "profiles.assign_model":
            self._fields(payload, {"profile_id", "model_name"})
            return self._host.assign_profile_model(
                self._required_text(payload, "profile_id", 32),
                self._required_text(payload, "model_name", 256),
            )
        if command == "conversations.create":
            self._fields(payload, {"title"})
            title = payload.get("title")
            if title is not None and (not isinstance(title, str) or len(title.encode("utf-8")) > 800):
                raise IpcProtocolError("title must be a string of at most 800 UTF-8 bytes")
            return asdict(self._host.create_conversation(title=title))
        if command == "conversations.list":
            self._fields(payload, {"limit"})
            limit = payload.get("limit", 50)
            if type(limit) is not int:
                raise IpcProtocolError("limit must be an integer")
            return [asdict(item) for item in self._host.list_conversations(limit=limit)]
        if command == "conversations.messages":
            self._fields(payload, {"conversation_id", "limit"})
            limit = payload.get("limit", 500)
            if type(limit) is not int:
                raise IpcProtocolError("limit must be an integer")
            return [
                asdict(item)
                for item in self._host.get_messages(
                    self._required_text(payload, "conversation_id", 128), limit=limit
                )
            ]
        if command == "chat.start":
            self._fields(payload, {"conversation_id", "content", "model", "skill_ids", "system_prompt", "options", "keep_alive"})
            request = ChatStartRequest(
                conversation_id=self._required_text(payload, "conversation_id", 128),
                content=self._required_text(payload, "content", MAX_TEXT_BYTES),
                model=self._required_text(payload, "model", 256),
                skill_ids=payload.get("skill_ids", ()),
                system_prompt=payload.get("system_prompt"),
                options=payload.get("options", {}),
                keep_alive=payload.get("keep_alive"),
            )
            handle = self._host.start_chat(request)
            with self._stream_lock:
                if len(self._streams) >= MAX_RETAINED_STREAMS:
                    handle.cancel()
                    raise IpcProtocolError("too many retained chat streams; consume or cancel existing streams")
                self._streams[handle.stream_id] = handle
            return {"stream_id": handle.stream_id}
        if command == "chat.cancel":
            self._fields(payload, {"stream_id"})
            stream_id = self._required_text(payload, "stream_id", 128)
            return {"cancelled": self._host.cancel_chat(ChatCancelRequest(stream_id))}
        if command == "chat.next_event":
            self._fields(payload, {"stream_id", "timeout"})
            stream_id = self._required_text(payload, "stream_id", 128)
            timeout = payload.get("timeout", 1.0)
            if isinstance(timeout, bool) or not isinstance(timeout, (int, float)) or not 0 <= timeout <= MAX_EVENT_WAIT_SECONDS:
                raise IpcProtocolError("timeout must be between 0 and 25 seconds")
            with self._stream_lock:
                handle = self._streams.get(stream_id)
            if handle is None:
                raise KeyError("unknown stream_id")
            event = handle.get(timeout=float(timeout))
            result = event.to_dict()
            if event.kind in {"completed", "cancelled", "error"}:
                with self._stream_lock:
                    if self._streams.get(stream_id) is handle:
                        self._streams.pop(stream_id, None)
            return result
        if command == "calculator.evaluate":
            self._fields(payload, {"expression"})
            expression = self._required_text(payload, "expression", 256)
            return {"value": self._host.evaluate(expression)}
        raise IpcProtocolError("command is not in the host allowlist")

    @staticmethod
    def _fields(payload: dict[str, Any], allowed: set[str]) -> None:
        unknown = set(payload) - allowed
        if unknown:
            raise IpcProtocolError(f"unsupported payload fields: {sorted(unknown)}")

    @staticmethod
    def _tags(payload: dict[str, Any]) -> list[str]:
        tags = payload.get("tags", [])
        if not isinstance(tags, list) or len(tags) > 8 or not all(
            isinstance(tag, str) for tag in tags
        ):
            raise IpcProtocolError("tags must be a list of at most 8 strings")
        return tags

    @staticmethod
    def _required_text(payload: dict[str, Any], name: str, maximum: int) -> str:
        value = payload.get(name)
        if not isinstance(value, str) or not value.strip():
            raise IpcProtocolError(f"{name} must be a non-empty string")
        if len(value.encode("utf-8")) > maximum:
            raise IpcProtocolError(f"{name} exceeds the size limit")
        return value

    @staticmethod
    def _unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
        result: dict[str, Any] = {}
        for key, value in pairs:
            if key in result:
                raise IpcProtocolError(f"duplicate JSON field: {key}")
            result[key] = value
        return result

    @staticmethod
    def _reject_constant(value: str) -> None:
        raise IpcProtocolError(f"invalid JSON number: {value}")

    @staticmethod
    def _error(request_id: str | None, code: str, message: str) -> dict[str, Any]:
        return {
            "contract_version": 1,
            "request_id": request_id,
            "ok": False,
            "error": {"code": code, "message": message},
        }
