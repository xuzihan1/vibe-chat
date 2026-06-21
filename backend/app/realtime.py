from __future__ import annotations

import asyncio
import sqlite3
from dataclasses import dataclass, field

from fastapi import WebSocket

from .store import RuntimeStore


@dataclass
class RealtimeCoordinator:
    store: RuntimeStore
    sockets: dict[str, WebSocket] = field(default_factory=dict)
    lock: asyncio.Lock = field(default_factory=asyncio.Lock)

    async def register(self, connection_id: str, websocket: WebSocket) -> None:
        async with self.lock:
            previous = self.sockets.get(connection_id)
            if previous is not None:
                await previous.close(code=4009, reason="connection_replaced")
                self.store.disconnect(connection_id)
            self.store.connect(connection_id)
            self.sockets[connection_id] = websocket

    async def unregister(self, connection_id: str, websocket: WebSocket) -> None:
        async with self.lock:
            if self.sockets.get(connection_id) is websocket:
                self.sockets.pop(connection_id, None)
                self.store.disconnect(connection_id)

    async def publish(
        self, connection_id: str, command_id: str, text: str
    ) -> dict[str, object]:
        try:
            sequence = self.store.append_message(connection_id, command_id, text)
        except sqlite3.IntegrityError:
            return {
                "type": "error",
                "code": "DUPLICATE_COMMAND",
                "message": "这条探针消息已经处理。",
            }
        event: dict[str, object] = {
            "type": "probe_message",
            "event_id": f"probe-{sequence}",
            "sequence": sequence,
            "connection_id": connection_id,
            "payload": {"text": text},
        }
        dead: list[tuple[str, WebSocket]] = []
        for socket_id, socket in list(self.sockets.items()):
            try:
                await socket.send_json(event)
            except RuntimeError:
                dead.append((socket_id, socket))
        for socket_id, socket in dead:
            await self.unregister(socket_id, socket)
        return event

