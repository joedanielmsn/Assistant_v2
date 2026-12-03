"""Line-framed stdio entry point for the packaged HLNA desktop sidecar."""

from __future__ import annotations

import argparse
import json
import sys
import traceback
from pathlib import Path
from typing import BinaryIO, Callable

from hlna.app.host import HostRuntime
from hlna.app.ipc import MAX_REQUEST_BYTES, IpcCommandRouter


PROTOCOL_VERSION = 1
MAX_FRAME_BYTES = MAX_REQUEST_BYTES


def _write_json_line(stream: BinaryIO, value: dict[str, object]) -> None:
    encoded = json.dumps(value, ensure_ascii=False, separators=(",", ":"), allow_nan=False).encode("utf-8")
    stream.write(encoded + b"\n")
    stream.flush()


def _read_request_line(stream: BinaryIO) -> tuple[bytes | None, bool]:
    """Read at most one frame plus one byte; drain an oversized frame safely."""
    raw = stream.readline(MAX_FRAME_BYTES + 1)
    if not raw:
        return None, False
    if len(raw) <= MAX_FRAME_BYTES:
        return raw, False
    if not raw.endswith(b"\n"):
        while True:
            remainder = stream.readline(8192)
            if not remainder or remainder.endswith(b"\n"):
                break
    return None, True


def run_sidecar(
    data_dir: Path | str,
    stdin: BinaryIO,
    stdout: BinaryIO,
    stderr: object,
    *,
    host_factory: Callable[..., HostRuntime] = HostRuntime.from_settings,
) -> int:
    """Serve JSONL requests until the parent closes stdin; stdout is protocol-only."""
    host: HostRuntime | None = None
    try:
        data_path = Path(data_dir).expanduser().resolve()
        host = host_factory(data_path, data_path / "settings.json")
        router = IpcCommandRouter(host)
        _write_json_line(stdout, {
            "kind": "ready",
            "protocol_version": PROTOCOL_VERSION,
        })
        while True:
            raw, oversized = _read_request_line(stdin)
            if raw is None and not oversized:
                break
            if oversized:
                response = router.dispatch_json(b" " * (MAX_FRAME_BYTES + 1))
            else:
                response = router.dispatch_json(raw or b"")
            stdout.write(response.encode("utf-8") + b"\n")
            stdout.flush()
        return 0
    except Exception:
        traceback.print_exc(file=stderr)
        return 1
    finally:
        if host is not None:
            try:
                host.close()
            except Exception:
                traceback.print_exc(file=stderr)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="HLNA local desktop sidecar")
    parser.add_argument("--data-dir", required=True, help="trusted per-user HLNA data directory")
    args = parser.parse_args(argv)
    return run_sidecar(args.data_dir, sys.stdin.buffer, sys.stdout.buffer, sys.stderr)


if __name__ == "__main__":
    raise SystemExit(main())
