from __future__ import annotations

import asyncio
import sqlite3
from dataclasses import dataclass, field

from fastapi import WebSocket

from .store import RuntimeStore


@dataclass
class ChatCoordinator:
    store: RuntimeStore
    sockets: dict[str, dict[str, WebSocket]] = field(default_factory=dict)
    lock: asyncio.Lock = field(default_factory=asyncio.Lock)

    async def join(self, session_id: str, participant_id: str, socket: WebSocket) -> dict[str, object]:
        state = self.store.chat_join(session_id, participant_id)
        async with self.lock:
            self.sockets.setdefault(session_id, {})[participant_id] = socket
        await self.broadcast(session_id, {"type": "member_joined", "participant_id": participant_id, "identity": state["identity"]})
        return state

    async def send(self, session_id: str, participant_id: str, command_id: str, body: str) -> dict[str, object]:
        try:
            message = self.store.append_chat_message(session_id, participant_id, command_id, body)
        except sqlite3.IntegrityError:
            return {"type": "error", "code": "DUPLICATE_COMMAND", "message": "这条消息已经发送。"}
        except PermissionError:
            return {"type": "error", "code": "CHAT_ENDED", "message": "本轮聊天已经结束。"}
        event = {"type": "chat_message", **message}
        await self.broadcast(session_id, event)
        return event

    async def leave(self, session_id: str, participant_id: str, socket: WebSocket) -> None:
        async with self.lock:
            if self.sockets.get(session_id, {}).get(participant_id) is socket:
                self.sockets[session_id].pop(participant_id, None)
        state = self.store.chat_leave(session_id, participant_id)
        await self.broadcast(session_id, {"type": "member_left", "participant_id": participant_id, **state})

    async def broadcast(self, session_id: str, event: dict[str, object]) -> None:
        for socket in list(self.sockets.get(session_id, {}).values()):
            try:
                await socket.send_json(event)
            except RuntimeError:
                pass
