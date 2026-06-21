from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum

from .models import ConversationNeed, EmotionProfile, ProcessingStage


MATCH_THRESHOLD = 55.0


class RoomKind(StrEnum):
    HEARD = "互相听见"
    NAME_TOGETHER = "一起命名"
    COOL_DOWN = "降温陪伴"


@dataclass(frozen=True)
class Candidate:
    candidate_id: str
    profile: EmotionProfile
    entered_at: float
    online: bool = True
    available: bool = True


@dataclass(frozen=True)
class RoomCandidate:
    room_id: str
    kind: RoomKind
    members: tuple[EmotionProfile, ...]
    created_at: float
    open: bool = True
    profile_fresh: bool = True


@dataclass(frozen=True)
class Score:
    target_id: str
    components: dict[str, float]
    total: float
    reason: str


SUPPORT = {
    ConversationNeed.LISTENED,
    ConversationNeed.UNDERSTOOD,
    ConversationNeed.SOOTHED,
    ConversationNeed.QUIET_COMPANY,
}
EXPLORE = {ConversationNeed.SORT_TOGETHER, ConversationNeed.NEW_PERSPECTIVE}
ACTION = {ConversationNeed.ACTION_ADVICE}
LIGHT = {ConversationNeed.LIGHT_CHAT}


def _need_group(need: str) -> str:
    value = ConversationNeed(need)
    if value in SUPPORT:
        return "support"
    if value in EXPLORE:
        return "explore"
    if value in ACTION:
        return "action"
    return "light"


def one_to_one_filter(a: EmotionProfile, b: EmotionProfile) -> str | None:
    if int(a.risk_level) == 2 or int(b.risk_level) == 2:
        return "risk_blocked"
    capacities = tuple(sorted((a.capacity, b.capacity)))
    if capacities[0] == 0 and capacities[1] != 3:
        return "capacity_blocked"
    if a.valence < 0 and b.valence < 0:
        if (a.intensity >= 4 and b.intensity >= 4) or (a.arousal >= 4 and b.arousal >= 4):
            return "dual_high_negative_blocked"
    return None


def _need_score(a: str, b: str) -> float:
    pair = tuple(sorted((_need_group(a), _need_group(b))))
    matrix = {
        ("support", "support"): 20,
        ("explore", "support"): 14,
        ("action", "support"): 6,
        ("light", "support"): 12,
        ("explore", "explore"): 20,
        ("action", "explore"): 18,
        ("explore", "light"): 8,
        ("action", "action"): 16,
        ("action", "light"): 4,
        ("light", "light"): 20,
    }
    return float(matrix[pair])


def _emotion_weights(profile: EmotionProfile) -> dict[str, float]:
    weights = {str(profile.primary_emotion): 1.0}
    for emotion in profile.secondary_emotions:
        weights[str(emotion)] = max(weights.get(str(emotion), 0), 0.5)
    return weights


def _emotion_score(a: EmotionProfile, b: EmotionProfile) -> float:
    wa, wb = _emotion_weights(a), _emotion_weights(b)
    labels = set(wa) | set(wb)
    denominator = sum(max(wa.get(label, 0), wb.get(label, 0)) for label in labels)
    return 0.0 if denominator == 0 else 10 * sum(min(wa.get(label, 0), wb.get(label, 0)) for label in labels) / denominator


def _rhythm_score(a: int, b: int) -> float:
    return float({0: 10, 1: 8, 2: 5, 3: 2, 4: 0}[abs(a - b)])


def _negative_margin(a: EmotionProfile, b: EmotionProfile) -> float:
    negative = [profile.intensity for profile in (a, b) if profile.valence < 0]
    if not negative:
        return 10.0
    return float({1: 10, 2: 8, 3: 6, 4: 4, 5: 2}[max(negative)])


def _stage_score(a: str, b: str) -> float:
    order = ["觉察", "命名", "调节", "理解", "行动"]
    matrix = [
        [10, 10, 6, 6, 4],
        [10, 10, 6, 8, 5],
        [6, 6, 10, 3, 1],
        [6, 8, 3, 10, 9],
        [4, 5, 1, 9, 10],
    ]
    return float(matrix[order.index(str(a))][order.index(str(b))])


def score_one_to_one(user: EmotionProfile, candidate: Candidate) -> Score | None:
    if not candidate.online or not candidate.available or one_to_one_filter(user, candidate.profile):
        return None
    p = candidate.profile
    components = {
        "capacity": float({0: 0, 1: 8, 2: 14, 3: 20}[user.capacity] + {0: 0, 1: 8, 2: 14, 3: 20}[p.capacity]),
        "need": _need_score(str(user.conversation_need), str(p.conversation_need)),
        "emotion": _emotion_score(user, p),
        "rhythm": _rhythm_score(user.arousal, p.arousal),
        "negative_margin": _negative_margin(user, p),
        "stage": _stage_score(str(user.processing_stage), str(p.processing_stage)),
    }
    total = round(sum(components.values()), 2)
    if total < MATCH_THRESHOLD:
        return None
    reason = "你们此刻的交流需要与彼此可承载的节奏较为合适。"
    return Score(candidate.candidate_id, components, total, reason)


def rank_one_to_one(user: EmotionProfile, candidates: list[Candidate]) -> list[Score]:
    scored = [(score_one_to_one(user, candidate), candidate) for candidate in candidates]
    valid = [(score, candidate) for score, candidate in scored if score is not None]
    valid.sort(key=lambda item: (-item[0].total, -item[0].components["capacity"], -item[0].components["need"], item[1].entered_at, item[1].candidate_id))
    return [item[0] for item in valid]


def room_filter(user: EmotionProfile, room: RoomCandidate) -> str | None:
    if int(user.risk_level) == 2 or not room.open or not room.profile_fresh:
        return "room_unavailable"
    if len(room.members) >= 4:
        return "room_full"
    if (int(user.risk_level) == 1 or user.capacity == 0) and room.kind != RoomKind.COOL_DOWN:
        return "cool_down_only"
    average = (sum(member.capacity for member in room.members) + user.capacity) / (len(room.members) + 1)
    if average < 1.0:
        return "capacity_average_blocked"
    return None


def score_room(user: EmotionProfile, room: RoomCandidate) -> Score | None:
    if room_filter(user, room):
        return None
    group = _need_group(str(user.conversation_need))
    need_matrix = {
        RoomKind.HEARD: {"support": 30, "explore": 18, "action": 6, "light": 12},
        RoomKind.NAME_TOGETHER: {"support": 16, "explore": 30, "action": 18, "light": 6},
        RoomKind.COOL_DOWN: {"support": 30, "explore": 10, "action": 2, "light": 14},
    }
    stage_matrix = {
        RoomKind.HEARD: {"觉察": 16, "命名": 20, "调节": 12, "理解": 16, "行动": 8},
        RoomKind.NAME_TOGETHER: {"觉察": 20, "命名": 20, "调节": 8, "理解": 16, "行动": 10},
        RoomKind.COOL_DOWN: {"觉察": 12, "命名": 10, "调节": 20, "理解": 6, "行动": 2},
    }
    average_capacity = (sum(member.capacity for member in room.members) + user.capacity) / (len(room.members) + 1)
    capacity_score = 8 if average_capacity < 1.5 else 12 if average_capacity < 2 else 16 if average_capacity < 2.5 else 20
    emotion_score = 5.0 if not room.members else sum(_emotion_score(user, member) for member in room.members) / len(room.members)
    rhythm_score = 5.0 if not room.members else _rhythm_score(user.arousal, round(sum(member.arousal for member in room.members) / len(room.members)))
    ready_score = {0: 2, 1: 10, 2: 8, 3: 6}[len(room.members)]
    components = {
        "need": float(need_matrix[room.kind][group]),
        "stage": float(stage_matrix[room.kind][str(user.processing_stage)]),
        "capacity": float(capacity_score),
        "emotion": emotion_score,
        "rhythm": rhythm_score,
        "ready": float(ready_score),
    }
    total = round(sum(components.values()), 2)
    if total < MATCH_THRESHOLD:
        return None
    return Score(room.room_id, components, total, f"这个房间的任务与当前交流节奏较为合适：{room.kind}。")


def rank_rooms(user: EmotionProfile, rooms: list[RoomCandidate]) -> list[Score]:
    by_id = {room.room_id: room for room in rooms}
    scores = [score for room in rooms if (score := score_room(user, room)) is not None]
    scores.sort(key=lambda score: (-score.total, -score.components["capacity"], -score.components["need"], -(len(by_id[score.target_id].members) == 1), by_id[score.target_id].created_at, score.target_id))
    return scores
