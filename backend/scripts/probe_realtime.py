"""Run a two-client smoke probe against a live VibeChat WebSocket endpoint."""

from __future__ import annotations

import asyncio
import json
import os

from websockets.asyncio.client import connect


async def receive_type(socket, expected: str) -> dict[str, object]:
    event = json.loads(await socket.recv())
    if event.get("type") != expected:
        raise RuntimeError(f"expected {expected}, received {event.get('type')}")
    return event


async def main() -> None:
    base_url = os.getenv("VIBECHAT_PROBE_WS_URL", "ws://127.0.0.1:8000/ws/probe")
    origin = os.getenv("VIBECHAT_PROBE_ORIGIN", "http://127.0.0.1:3000")
    async with connect(f"{base_url}?connection_id=smoke-one", origin=origin) as one:
        await receive_type(one, "connected")
        async with connect(f"{base_url}?connection_id=smoke-two", origin=origin) as two:
            await receive_type(two, "connected")
            await one.send(
                json.dumps(
                    {
                        "type": "probe_message",
                        "command_id": "smoke-command-1",
                        "payload": {"text": "ordered probe"},
                    }
                )
            )
            first = await receive_type(one, "probe_message")
            second = await receive_type(two, "probe_message")
            if first["sequence"] != second["sequence"]:
                raise RuntimeError("clients observed different sequence values")
            print(
                json.dumps(
                    {
                        "status": "passed",
                        "clients": 2,
                        "sequence": first["sequence"],
                    }
                )
            )


if __name__ == "__main__":
    asyncio.run(main())

