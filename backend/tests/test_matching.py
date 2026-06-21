from __future__ import annotations

from app.matching import Candidate, RoomCandidate, RoomKind, one_to_one_filter, rank_one_to_one, rank_rooms, room_filter, score_one_to_one
from app.models import EmotionProfile


def profile(**overrides) -> EmotionProfile:
    values = {
        "primary_emotion": "中性",
        "secondary_emotions": [],
        "product_tags": ["display only"],
        "valence": 0,
        "intensity": 2,
        "arousal": 2,
        "keywords": ["private"],
        "explanation": "private raw-derived explanation",
        "suitable_conversation": "talk",
        "processing_stage": "觉察",
        "conversation_need": "被倾听",
        "capacity": 2,
        "risk_level": 0,
        "suitable_for_human_match": True,
        "confidence": 0.9,
    }
    values.update(overrides)
    return EmotionProfile.model_validate(values)


def test_matrix_is_repeatable_and_product_tags_do_not_change_score():
    user = profile()
    candidates = [
        Candidate("b", profile(capacity=3), 1.0),
        Candidate("a", profile(capacity=3, product_tags=["entirely different"]), 1.0),
    ]
    first = rank_one_to_one(user, candidates)
    second = rank_one_to_one(user, list(reversed(candidates)))
    assert first == second
    assert [score.target_id for score in first] == ["a", "b"]
    assert first[0].total == first[1].total


def test_risk_capacity_and_dual_negative_hard_filters():
    base = profile(capacity=0)
    assert one_to_one_filter(base, profile(capacity=2)) == "capacity_blocked"
    assert one_to_one_filter(base, profile(capacity=3)) is None
    assert one_to_one_filter(profile(risk_level=2), profile(capacity=3)) == "risk_blocked"
    assert one_to_one_filter(
        profile(valence=-1, intensity=4, arousal=2),
        profile(valence=-2, intensity=4, arousal=2),
    ) == "dual_high_negative_blocked"


def test_need_matrix_and_capacity_change_ranking_not_privacy_reason():
    user = profile(conversation_need="被倾听", capacity=1)
    support = score_one_to_one(user, Candidate("support", profile(conversation_need="被理解", capacity=3), 2))
    action = score_one_to_one(user, Candidate("action", profile(conversation_need="获得行动建议", capacity=3), 1))
    assert support and action
    assert support.components["need"] == 20
    assert action.components["need"] == 6
    assert support.total > action.total
    assert "private" not in support.reason and str(support.total) not in support.reason


def test_emotion_overlap_is_at_most_ten_and_cannot_bypass_filter():
    user = profile(capacity=0, primary_emotion="悲伤")
    blocked = Candidate("blocked", profile(capacity=2, primary_emotion="悲伤"), 1)
    assert score_one_to_one(user, blocked) is None
    no_overlap = score_one_to_one(profile(capacity=3, primary_emotion="悲伤"), Candidate("x", profile(capacity=3, primary_emotion="高兴"), 1))
    overlap = score_one_to_one(profile(capacity=3, primary_emotion="悲伤"), Candidate("x", profile(capacity=3, primary_emotion="悲伤"), 1))
    assert no_overlap and overlap
    assert overlap.components["emotion"] - no_overlap.components["emotion"] == 10


def test_room_filters_risk_capacity_full_ended_and_stale():
    low_capacity = profile(capacity=0, risk_level=1)
    heard = RoomCandidate("heard", RoomKind.HEARD, (profile(capacity=3),), 1)
    cool = RoomCandidate("cool", RoomKind.COOL_DOWN, (profile(capacity=3),), 1)
    assert room_filter(low_capacity, heard) == "cool_down_only"
    assert room_filter(low_capacity, cool) is None
    assert room_filter(profile(), RoomCandidate("full", RoomKind.HEARD, tuple(profile() for _ in range(4)), 1)) == "room_full"
    assert room_filter(profile(), RoomCandidate("ended", RoomKind.HEARD, (), 1, open=False)) == "room_unavailable"
    assert room_filter(profile(), RoomCandidate("stale", RoomKind.HEARD, (), 1, profile_fresh=False)) == "room_unavailable"


def test_room_ranking_is_stable_and_threshold_is_not_lowered():
    user = profile(conversation_need="被倾听", processing_stage="命名", capacity=2)
    rooms = [
        RoomCandidate("b", RoomKind.HEARD, (profile(capacity=2),), 1),
        RoomCandidate("a", RoomKind.HEARD, (profile(capacity=2),), 1),
    ]
    assert [score.target_id for score in rank_rooms(user, rooms)] == ["a", "b"]
    incompatible = profile(conversation_need="获得行动建议", processing_stage="行动", capacity=1, arousal=5)
    assert rank_rooms(incompatible, [RoomCandidate("low", RoomKind.COOL_DOWN, (), 1)]) == []
