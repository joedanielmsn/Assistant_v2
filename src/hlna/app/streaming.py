"""Bounded background chat execution for blocking provider streams."""

from __future__ import annotations

import threading
import time
import uuid
from collections import deque
from collections.abc import Callable, Iterator

from hlna.app.contracts import AppEvent
from hlna.providers import ChatEvent


class ChatStreamCapacityError(RuntimeError):
    """The host has reached its configured concurrent-stream limit."""


class ChatStreamClosedError(RuntimeError):
    """The stream manager is shutting down."""


class ChatStreamHandle:
    """Thread-safe bounded event channel and cancellation handle."""

    def __init__(self, conversation_id: str, capacity: int) -> None:
        self.stream_id = str(uuid.uuid4())
        self.conversation_id = conversation_id
        self._capacity = capacity
        self._events: deque[AppEvent] = deque()
        self._condition = threading.Condition()
        self._cancel = threading.Event()
        self._terminal: AppEvent | None = None
        self._terminal_delivered = False
        self._thread: threading.Thread | None = None

    @property
    def is_alive(self) -> bool:
        return bool(self._thread and self._thread.is_alive())

    @property
    def cancelled(self) -> bool:
        return self._cancel.is_set()

    def cancel(self) -> None:
        self._cancel.set()
        with self._condition:
            self._condition.notify_all()

    def get(self, timeout: float | None = None) -> AppEvent:
        deadline = None if timeout is None else time.monotonic() + timeout
        with self._condition:
            while True:
                if self._events:
                    event = self._events.popleft()
                    self._condition.notify_all()
                    return event
                if self._terminal is not None and not self._terminal_delivered:
                    self._terminal_delivered = True
                    return self._terminal
                if self._terminal_delivered:
                    raise StopIteration
                remaining = None if deadline is None else deadline - time.monotonic()
                if remaining is not None and remaining <= 0:
                    raise TimeoutError("no chat event became available before timeout")
                self._condition.wait(remaining)

    def __iter__(self):
        while True:
            event = self.get()
            yield event
            if event.kind in {"completed", "cancelled", "error"}:
                return

    def _publish(self, event: AppEvent) -> bool:
        with self._condition:
            while len(self._events) >= self._capacity and not self._cancel.is_set():
                self._condition.wait(0.05)
            if self._cancel.is_set() or self._terminal is not None:
                return False
            self._events.append(event)
            self._condition.notify_all()
            return True

    def _finish(self, event: AppEvent) -> None:
        with self._condition:
            if self._terminal is None:
                self._terminal = event
            self._condition.notify_all()


class BackgroundChatRunner:
    """Runs a bounded number of blocking chat streams on daemon worker threads."""

    def __init__(
        self,
        *,
        max_concurrent: int = 2,
        queue_capacity: int = 64,
        on_idle: Callable[[], None] | None = None,
    ) -> None:
        if not 1 <= max_concurrent <= 16:
            raise ValueError("max_concurrent must be between 1 and 16")
        if not 1 <= queue_capacity <= 4096:
            raise ValueError("queue_capacity must be between 1 and 4096")
        self._max_concurrent = max_concurrent
        self._queue_capacity = queue_capacity
        self._on_idle = on_idle
        self._lock = threading.RLock()
        self._handles: dict[str, ChatStreamHandle] = {}
        self._closed = False

    @property
    def active_count(self) -> int:
        with self._lock:
            return len(self._handles)

    def submit(self, conversation_id: str, stream_factory: Callable[[], Iterator[ChatEvent]]) -> ChatStreamHandle:
        with self._lock:
            if self._closed:
                raise ChatStreamClosedError("chat stream runner is closed")
            if len(self._handles) >= self._max_concurrent:
                raise ChatStreamCapacityError("maximum concurrent chat streams reached")
            handle = ChatStreamHandle(conversation_id, self._queue_capacity)
            self._handles[handle.stream_id] = handle
            thread = threading.Thread(
                target=self._run,
                args=(handle, stream_factory),
                name=f"hlna-chat-{handle.stream_id[:8]}",
                daemon=True,
            )
            handle._thread = thread
            try:
                thread.start()
            except Exception:
                self._handles.pop(handle.stream_id, None)
                raise
            return handle

    def cancel(self, stream_id: str) -> bool:
        with self._lock:
            handle = self._handles.get(stream_id)
        if handle is None:
            return False
        handle.cancel()
        return True

    def shutdown(self, *, wait_timeout: float = 5.0) -> bool:
        if wait_timeout < 0:
            raise ValueError("wait_timeout must not be negative")
        with self._lock:
            self._closed = True
            handles = tuple(self._handles.values())
        for handle in handles:
            handle.cancel()
        deadline = time.monotonic() + wait_timeout
        for handle in handles:
            thread = handle._thread
            if thread is not None:
                thread.join(max(0.0, deadline - time.monotonic()))
        with self._lock:
            idle = not self._handles
        if idle and self._on_idle is not None:
            self._on_idle()
        return idle

    def _run(
        self,
        handle: ChatStreamHandle,
        stream_factory: Callable[[], Iterator[ChatEvent]],
    ) -> None:
        iterator: Iterator[ChatEvent] | None = None
        terminal: AppEvent | None = None
        completed = False
        try:
            if not handle.cancelled:
                iterator = stream_factory()
                for item in iterator:
                    if handle.cancelled:
                        break
                    if not isinstance(item, ChatEvent):
                        raise TypeError("chat service returned an invalid event")
                    if item.done:
                        terminal = AppEvent(
                            handle.stream_id, handle.conversation_id, "completed",
                            metadata=item.metadata,
                        )
                        completed = True
                        break
                    event = AppEvent(
                        handle.stream_id, handle.conversation_id, "delta",
                        content=item.content, metadata=item.metadata,
                    )
                    if not handle._publish(event):
                        break
            if handle.cancelled:
                terminal = AppEvent(handle.stream_id, handle.conversation_id, "cancelled")
            elif not completed and terminal is None:
                terminal = AppEvent(
                    handle.stream_id, handle.conversation_id, "error",
                    error_type="ChatStreamError",
                    error_message="Chat stream ended without a completion event.",
                )
        except Exception as exc:
            terminal = (
                AppEvent(handle.stream_id, handle.conversation_id, "cancelled")
                if handle.cancelled
                else AppEvent(
                    handle.stream_id, handle.conversation_id, "error",
                    error_type=type(exc).__name__,
                    error_message=str(exc),
                )
            )
        finally:
            if iterator is not None:
                close = getattr(iterator, "close", None)
                if callable(close):
                    try:
                        close()
                    except Exception:
                        pass
            if terminal is None:
                terminal = AppEvent(handle.stream_id, handle.conversation_id, "cancelled")
            handle._finish(terminal)
            callback = None
            with self._lock:
                self._handles.pop(handle.stream_id, None)
                if self._closed and not self._handles:
                    callback = self._on_idle
            if callback is not None:
                callback()
