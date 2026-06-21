from __future__ import annotations

import sqlite3
import json
import time
from uuid import uuid4
from contextlib import contextmanager
from pathlib import Path
from threading import Lock
from typing import Iterator

from .matching import Candidate, RoomCandidate, RoomKind, rank_one_to_one, rank_rooms
from .models import EmotionProfile, MatchMode


class RuntimeStore:
    def __init__(self, path: Path) -> None:
        self.path = path
        self._lock = Lock()

    @contextmanager
    def _connection(self) -> Iterator[sqlite3.Connection]:
        connection = sqlite3.connect(self.path, timeout=5)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        try:
            yield connection
        finally:
            connection.close()

    def migrate_and_clear_stale_runtime(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self._lock, self._connection() as connection:
            connection.executescript(
                """
                CREATE TABLE IF NOT EXISTS schema_version (
                    version INTEGER PRIMARY KEY
                );
                INSERT OR IGNORE INTO schema_version(version) VALUES (1);
                CREATE TABLE IF NOT EXISTS probe_connections (
                    connection_id TEXT PRIMARY KEY,
                    connected_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                );
                CREATE TABLE IF NOT EXISTS probe_messages (
                    sequence INTEGER PRIMARY KEY AUTOINCREMENT,
                    connection_id TEXT NOT NULL,
                    command_id TEXT NOT NULL UNIQUE,
                    body TEXT NOT NULL CHECK(length(body) BETWEEN 1 AND 500)
                );
                CREATE TABLE IF NOT EXISTS match_waiters (
                    participant_id TEXT PRIMARY KEY,
                    mode TEXT NOT NULL CHECK(mode IN ('one_to_one', 'room')),
                    profile_json TEXT NOT NULL,
                    entered_at REAL NOT NULL,
                    active INTEGER NOT NULL DEFAULT 1 CHECK(active IN (0, 1))
                );
                CREATE TABLE IF NOT EXISTS match_rooms (
                    room_id TEXT PRIMARY KEY,
                    kind TEXT NOT NULL,
                    created_at REAL NOT NULL,
                    state TEXT NOT NULL DEFAULT 'open' CHECK(state IN ('open', 'ended'))
                );
                CREATE TABLE IF NOT EXISTS match_room_members (
                    room_id TEXT NOT NULL REFERENCES match_rooms(room_id) ON DELETE CASCADE,
                    participant_id TEXT NOT NULL UNIQUE,
                    profile_json TEXT NOT NULL,
                    PRIMARY KEY(room_id, participant_id)
                );
                CREATE TABLE IF NOT EXISTS match_sessions (
                    session_id TEXT PRIMARY KEY,
                    mode TEXT NOT NULL,
                    created_at REAL NOT NULL
                );
                CREATE TABLE IF NOT EXISTS match_session_members (
                    session_id TEXT NOT NULL REFERENCES match_sessions(session_id) ON DELETE CASCADE,
                    participant_id TEXT PRIMARY KEY
                );
                CREATE TABLE IF NOT EXISTS chat_sessions (
                    session_id TEXT PRIMARY KEY,
                    active INTEGER NOT NULL DEFAULT 1 CHECK(active IN (0, 1))
                );
                CREATE TABLE IF NOT EXISTS chat_identities (
                    session_id TEXT NOT NULL,
                    participant_id TEXT PRIMARY KEY,
                    nickname TEXT NOT NULL,
                    voice_seed TEXT NOT NULL,
                    identity_type TEXT NOT NULL DEFAULT 'human'
                );
                CREATE TABLE IF NOT EXISTS chat_presence (
                    session_id TEXT NOT NULL,
                    participant_id TEXT PRIMARY KEY
                );
                CREATE TABLE IF NOT EXISTS chat_messages (
                    sequence INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT NOT NULL,
                    command_id TEXT NOT NULL UNIQUE,
                    participant_id TEXT NOT NULL,
                    nickname TEXT NOT NULL,
                    body TEXT NOT NULL CHECK(length(body) BETWEEN 1 AND 500),
                    created_at REAL NOT NULL
                );
                DELETE FROM probe_messages;
                DELETE FROM probe_connections;
                DELETE FROM match_session_members;
                DELETE FROM match_sessions;
                DELETE FROM match_room_members;
                DELETE FROM match_rooms;
                DELETE FROM match_waiters;
                DELETE FROM chat_messages;
                DELETE FROM chat_presence;
                DELETE FROM chat_identities;
                DELETE FROM chat_sessions;
                """
            )
            connection.commit()

    def connect(self, connection_id: str) -> None:
        with self._lock, self._connection() as connection:
            connection.execute(
                "INSERT INTO probe_connections(connection_id) VALUES (?)",
                (connection_id,),
            )
            connection.commit()

    def disconnect(self, connection_id: str) -> None:
        with self._lock, self._connection() as connection:
            connection.execute(
                "DELETE FROM probe_connections WHERE connection_id = ?",
                (connection_id,),
            )
            active = connection.execute(
                "SELECT COUNT(*) AS count FROM probe_connections"
            ).fetchone()["count"]
            if active == 0:
                connection.execute("DELETE FROM probe_messages")
            connection.commit()

    def append_message(self, connection_id: str, command_id: str, body: str) -> int:
        with self._lock, self._connection() as connection:
            cursor = connection.execute(
                """
                INSERT INTO probe_messages(connection_id, command_id, body)
                VALUES (?, ?, ?)
                """,
                (connection_id, command_id, body),
            )
            connection.commit()
            return int(cursor.lastrowid)

    def counts(self) -> tuple[int, int]:
        with self._connection() as connection:
            connections = connection.execute(
                "SELECT COUNT(*) AS count FROM probe_connections"
            ).fetchone()["count"]
            messages = connection.execute(
                "SELECT COUNT(*) AS count FROM probe_messages"
            ).fetchone()["count"]
            return int(connections), int(messages)

    def join_match(self, participant_id: str, mode: MatchMode, profile: EmotionProfile) -> dict[str, object]:
        now = time.time()
        encoded = profile.model_dump_json()
        with self._lock, self._connection() as connection:
            connection.execute("BEGIN IMMEDIATE")
            existing = connection.execute(
                "SELECT session_id FROM match_session_members WHERE participant_id = ?",
                (participant_id,),
            ).fetchone()
            if existing:
                connection.rollback()
                return {"status": "matched", "target_id": existing["session_id"]}
            if mode == MatchMode.ROOM:
                existing_room = connection.execute(
                    "SELECT room_id FROM match_room_members WHERE participant_id = ?",
                    (participant_id,),
                ).fetchone()
                if existing_room:
                    waiter = connection.execute(
                        "SELECT entered_at FROM match_waiters WHERE participant_id = ? AND active = 1 AND mode = 'room'",
                        (participant_id,),
                    ).fetchone()
                    connection.rollback()
                    return {
                        "status": "waiting",
                        "fallback_available_at": (waiter["entered_at"] if waiter else now) + 8,
                    }
            connection.execute("DELETE FROM match_waiters WHERE participant_id = ?", (participant_id,))
            if mode == MatchMode.ONE_TO_ONE:
                rows = connection.execute(
                    "SELECT participant_id, profile_json, entered_at FROM match_waiters WHERE active = 1 AND mode = 'one_to_one' AND participant_id != ?",
                    (participant_id,),
                ).fetchall()
                candidates = [Candidate(row["participant_id"], EmotionProfile.model_validate_json(row["profile_json"]), row["entered_at"]) for row in rows]
                ranked = rank_one_to_one(profile, candidates)
                if ranked:
                    winner = ranked[0]
                    session_id = f"one-{uuid4()}"
                    connection.execute("INSERT INTO match_sessions VALUES (?, 'one_to_one', ?)", (session_id, now))
                    connection.executemany(
                        "INSERT INTO match_session_members(session_id, participant_id) VALUES (?, ?)",
                        [(session_id, participant_id), (session_id, winner.target_id)],
                    )
                    connection.execute("DELETE FROM match_waiters WHERE participant_id = ?", (winner.target_id,))
                    connection.commit()
                    return {"status": "matched", "target_id": session_id, "reason": winner.reason}
            else:
                rooms = self._room_candidates(connection)
                ranked_rooms = rank_rooms(profile, rooms)
                if ranked_rooms:
                    winner = ranked_rooms[0]
                    count = connection.execute("SELECT COUNT(*) AS count FROM match_room_members WHERE room_id = ?", (winner.target_id,)).fetchone()["count"]
                    if count < 4:
                        connection.execute("INSERT INTO match_room_members VALUES (?, ?, ?)", (winner.target_id, participant_id, encoded))
                        session_id = f"room-{winner.target_id}"
                        connection.execute("INSERT OR IGNORE INTO match_sessions VALUES (?, 'room', ?)", (session_id, now))
                        connection.execute("INSERT INTO match_session_members VALUES (?, ?)", (session_id, participant_id))
                        if count == 1:
                            first = connection.execute("SELECT participant_id FROM match_room_members WHERE room_id = ? AND participant_id != ? ORDER BY participant_id LIMIT 1", (winner.target_id, participant_id)).fetchone()
                            if first:
                                connection.execute("INSERT OR IGNORE INTO match_session_members VALUES (?, ?)", (session_id, first["participant_id"]))
                                connection.execute("DELETE FROM match_waiters WHERE participant_id = ?", (first["participant_id"],))
                        connection.commit()
                        return {"status": "matched", "target_id": session_id, "reason": winner.reason}
                kind = self._room_kind(profile)
                room_id = f"waiting-{uuid4()}"
                connection.execute("INSERT INTO match_rooms VALUES (?, ?, ?, 'open')", (room_id, kind, now))
                connection.execute("INSERT INTO match_room_members VALUES (?, ?, ?)", (room_id, participant_id, encoded))
            connection.execute(
                "INSERT INTO match_waiters(participant_id, mode, profile_json, entered_at, active) VALUES (?, ?, ?, ?, 1)",
                (participant_id, mode.value, encoded, now),
            )
            connection.commit()
            return {"status": "waiting", "fallback_available_at": now + 8}

    def match_status(self, participant_id: str) -> dict[str, object] | None:
        with self._connection() as connection:
            session = connection.execute("SELECT session_id FROM match_session_members WHERE participant_id = ?", (participant_id,)).fetchone()
            if session:
                return {"status": "matched", "target_id": session["session_id"]}
            waiter = connection.execute("SELECT mode, entered_at FROM match_waiters WHERE participant_id = ? AND active = 1", (participant_id,)).fetchone()
            if not waiter:
                return None
            elapsed = time.time() - waiter["entered_at"]
            return {
                "status": "no_match" if elapsed >= 8 else "waiting",
                "mode": waiter["mode"],
                "fallback_available_at": waiter["entered_at"] + 8,
                "fallback_options": ["continue_waiting", "switch_mode", "ai_companion", "exit"] if elapsed >= 8 else [],
            }

    def leave_match(self, participant_id: str) -> None:
        with self._lock, self._connection() as connection:
            connection.execute("BEGIN IMMEDIATE")
            connection.execute("DELETE FROM match_waiters WHERE participant_id = ?", (participant_id,))
            room = connection.execute("SELECT room_id FROM match_room_members WHERE participant_id = ?", (participant_id,)).fetchone()
            connection.execute("DELETE FROM match_room_members WHERE participant_id = ?", (participant_id,))
            connection.execute("DELETE FROM match_session_members WHERE participant_id = ?", (participant_id,))
            if room:
                count = connection.execute("SELECT COUNT(*) AS count FROM match_room_members WHERE room_id = ?", (room["room_id"],)).fetchone()["count"]
                if count == 0:
                    connection.execute("UPDATE match_rooms SET state = 'ended' WHERE room_id = ?", (room["room_id"],))
            connection.commit()

    def _room_candidates(self, connection: sqlite3.Connection) -> list[RoomCandidate]:
        rooms = []
        for row in connection.execute("SELECT room_id, kind, created_at, state FROM match_rooms").fetchall():
            members = connection.execute("SELECT profile_json FROM match_room_members WHERE room_id = ?", (row["room_id"],)).fetchall()
            rooms.append(RoomCandidate(row["room_id"], RoomKind(row["kind"]), tuple(EmotionProfile.model_validate_json(member["profile_json"]) for member in members), row["created_at"], row["state"] == "open", True))
        return rooms

    def chat_join(self, session_id: str, participant_id: str) -> dict[str, object]:
        with self._lock, self._connection() as connection:
            connection.execute("BEGIN IMMEDIATE")
            member = connection.execute("SELECT 1 FROM match_session_members WHERE session_id = ? AND participant_id = ?", (session_id, participant_id)).fetchone()
            if not member:
                connection.rollback()
                raise PermissionError("not_a_session_member")
            connection.execute("INSERT OR IGNORE INTO chat_sessions VALUES (?, 1)", (session_id,))
            identity = connection.execute("SELECT nickname, voice_seed, identity_type FROM chat_identities WHERE participant_id = ?", (participant_id,)).fetchone()
            if not identity:
                token = uuid4().hex
                adjectives = ["安静", "温暖", "清醒", "柔和", "从容", "明亮"]
                animals = ["海獭", "雨燕", "白鲸", "小鹿", "夜鹭", "海龟"]
                nickname = f"{adjectives[int(token[:2], 16) % len(adjectives)]}{animals[int(token[2:4], 16) % len(animals)]}"
                voice_seed = f"human-{token[4:16]}"
                connection.execute("INSERT INTO chat_identities VALUES (?, ?, ?, ?, 'human')", (session_id, participant_id, nickname, voice_seed))
                identity = {"nickname": nickname, "voice_seed": voice_seed, "identity_type": "human"}
            connection.execute("INSERT OR REPLACE INTO chat_presence VALUES (?, ?)", (session_id, participant_id))
            history = [dict(row) for row in connection.execute("SELECT sequence, participant_id, nickname, body, created_at FROM chat_messages WHERE session_id = ? ORDER BY sequence", (session_id,)).fetchall()]
            members = [dict(row) for row in connection.execute("SELECT participant_id, nickname, voice_seed, identity_type FROM chat_identities WHERE session_id = ? ORDER BY participant_id", (session_id,)).fetchall()]
            connection.commit()
            return {"identity": dict(identity), "history": history, "members": members}

    def append_chat_message(self, session_id: str, participant_id: str, command_id: str, body: str) -> dict[str, object]:
        with self._lock, self._connection() as connection:
            connection.execute("BEGIN IMMEDIATE")
            active = connection.execute("SELECT active FROM chat_sessions WHERE session_id = ?", (session_id,)).fetchone()
            present = connection.execute("SELECT 1 FROM chat_presence WHERE session_id = ? AND participant_id = ?", (session_id, participant_id)).fetchone()
            identity = connection.execute("SELECT nickname FROM chat_identities WHERE session_id = ? AND participant_id = ?", (session_id, participant_id)).fetchone()
            if not active or not active["active"] or not present or not identity:
                connection.rollback()
                raise PermissionError("chat_not_active")
            cursor = connection.execute("INSERT INTO chat_messages(session_id, command_id, participant_id, nickname, body, created_at) VALUES (?, ?, ?, ?, ?, ?)", (session_id, command_id, participant_id, identity["nickname"], body, time.time()))
            row = connection.execute("SELECT sequence, participant_id, nickname, body, created_at FROM chat_messages WHERE sequence = ?", (cursor.lastrowid,)).fetchone()
            connection.commit()
            return dict(row)

    def chat_leave(self, session_id: str, participant_id: str) -> dict[str, object]:
        with self._lock, self._connection() as connection:
            connection.execute("BEGIN IMMEDIATE")
            connection.execute("DELETE FROM chat_presence WHERE session_id = ? AND participant_id = ?", (session_id, participant_id))
            mode = connection.execute("SELECT mode FROM match_sessions WHERE session_id = ?", (session_id,)).fetchone()
            remaining = connection.execute("SELECT COUNT(*) AS count FROM chat_presence WHERE session_id = ?", (session_id,)).fetchone()["count"]
            if mode and mode["mode"] == "one_to_one":
                connection.execute("UPDATE chat_sessions SET active = 0 WHERE session_id = ?", (session_id,))
            if remaining == 0:
                connection.execute("DELETE FROM chat_messages WHERE session_id = ?", (session_id,))
                connection.execute("DELETE FROM chat_identities WHERE session_id = ?", (session_id,))
                connection.execute("DELETE FROM chat_sessions WHERE session_id = ?", (session_id,))
            connection.commit()
            return {"remaining": int(remaining), "ended": bool(mode and mode["mode"] == "one_to_one") or remaining == 0}

    def chat_message_count(self, session_id: str) -> int:
        with self._connection() as connection:
            return int(connection.execute("SELECT COUNT(*) AS count FROM chat_messages WHERE session_id = ?", (session_id,)).fetchone()["count"])

    def create_demo_match(self, participant_id: str, mode: MatchMode) -> dict[str, object]:
        now = time.time()
        session_id = f"demo-{uuid4()}"
        simulated = [
            ("晨光", "ai-simulated-dawn"),
            ("微风", "ai-simulated-breeze"),
            ("星河", "ai-simulated-starlight"),
        ]
        admitted = simulated[:1] if mode == MatchMode.ONE_TO_ONE else simulated
        with self._lock, self._connection() as connection:
            connection.execute("BEGIN IMMEDIATE")
            connection.execute("DELETE FROM match_waiters WHERE participant_id = ?", (participant_id,))
            connection.execute("DELETE FROM match_session_members WHERE participant_id = ?", (participant_id,))
            connection.execute("INSERT INTO match_sessions VALUES (?, ?, ?)", (session_id, mode.value, now))
            connection.execute("INSERT INTO match_session_members VALUES (?, ?)", (session_id, participant_id))
            connection.execute("INSERT INTO chat_sessions VALUES (?, 1)", (session_id,))
            for index, (name, voice_seed) in enumerate(admitted, start=1):
                connection.execute(
                    "INSERT INTO chat_identities(session_id, participant_id, nickname, voice_seed, identity_type) VALUES (?, ?, ?, ?, 'ai_simulated')",
                    (session_id, f"ai-simulated-{index}-{uuid4().hex[:8]}", f"AI 模拟用户 · {name}", voice_seed),
                )
            connection.commit()
        return {
            "status": "matched",
            "target_id": session_id,
            "reason": "你已主动启用演示模式；所有模拟参与者都会持续明确标注。",
            "demo_mode": True,
        }

    @staticmethod
    def _room_kind(profile: EmotionProfile) -> str:
        if int(profile.risk_level) == 1 or profile.capacity == 0 or str(profile.processing_stage) == "调节":
            return RoomKind.COOL_DOWN.value
        if str(profile.conversation_need) in {"一起梳理", "换个角度看问题", "获得行动建议"}:
            return RoomKind.NAME_TOGETHER.value
        return RoomKind.HEARD.value
