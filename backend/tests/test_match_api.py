from __future__ import annotations

from unittest.mock import patch
from concurrent.futures import ThreadPoolExecutor

from app.models import EmotionProfile, MatchMode
from app.safety import enforce_safety


def payload(participant_id: str, mode: str = "one_to_one", **overrides):
    profile = {
        "primary_emotion": "中性", "secondary_emotions": [], "product_tags": ["display"],
        "valence": 0, "intensity": 2, "arousal": 2, "keywords": ["private"],
        "explanation": "private", "suitable_conversation": "talk", "processing_stage": "觉察",
        "conversation_need": "被倾听", "capacity": 3, "risk_level": 0,
        "suitable_for_human_match": True, "confidence": 0.9,
    }
    profile.update(overrides)
    return {"participant_id": participant_id, "match_mode": mode, "profile": profile}


def test_two_users_match_atomically_and_cannot_enter_twice(client):
    first = client.post("/v1/matches/join", json=payload("first"))
    assert first.status_code == 200 and first.json()["status"] == "waiting"
    second = client.post("/v1/matches/join", json=payload("second"))
    assert second.status_code == 200 and second.json()["status"] == "matched"
    session = second.json()["target_id"]
    assert client.get("/v1/matches/first").json()["target_id"] == session
    assert client.post("/v1/matches/join", json=payload("first")).json()["target_id"] == session


def test_risk_two_never_joins_human_pool(client):
    response = client.post("/v1/matches/join", json=payload("risk", risk_level=2, suitable_for_human_match=False, capacity=0))
    assert response.status_code == 409
    assert client.get("/v1/matches/risk").status_code == 404


def test_low_risk_model_boolean_cannot_silently_block_human_matching():
    parsed = EmotionProfile.model_validate(payload("safe", suitable_for_human_match=False)["profile"])
    decision = enforce_safety(parsed)
    assert decision.human_match_allowed is True
    assert decision.profile.suitable_for_human_match is True


def test_browser_cors_preflight_allows_match_exit(client):
    response = client.options(
        "/v1/matches/browser-user",
        headers={"origin": "http://localhost:3000", "access-control-request-method": "DELETE"},
    )
    assert response.status_code == 200
    assert "DELETE" in response.headers["access-control-allow-methods"]


def test_eight_second_fallback_is_explicit_and_leave_removes_candidate(client):
    with patch("app.store.time.time", return_value=100.0):
        client.post("/v1/matches/join", json=payload("waiting"))
    with patch("app.store.time.time", return_value=107.99):
        assert client.get("/v1/matches/waiting").json()["fallback_options"] == []
    with patch("app.store.time.time", return_value=108.0):
        result = client.get("/v1/matches/waiting").json()
        assert result["status"] == "no_match"
        assert result["fallback_options"] == ["continue_waiting", "switch_mode", "ai_companion", "exit"]
    assert client.delete("/v1/matches/waiting").status_code == 204
    assert client.get("/v1/matches/waiting").status_code == 404


def test_room_fifth_user_is_not_admitted_and_risk_one_uses_cool_down(client):
    first = client.post("/v1/matches/join", json=payload("r1", "room", risk_level=1, capacity=0)).json()
    assert first["status"] == "waiting"
    for participant in ("r2", "r3", "r4"):
        response = client.post("/v1/matches/join", json=payload(participant, "room", capacity=3))
        assert response.status_code == 200
    fifth = client.post("/v1/matches/join", json=payload("r5", "room", capacity=3)).json()
    assert fifth["status"] == "waiting"


def test_repeated_room_join_is_idempotent_instead_of_self_matching(client):
    first = client.post("/v1/matches/join", json=payload("same-room-user", "room"))
    repeated = client.post("/v1/matches/join", json=payload("same-room-user", "room"))
    assert first.status_code == 200 and first.json()["status"] == "waiting"
    assert repeated.status_code == 200 and repeated.json()["status"] == "waiting"
    store = client.app.state.store
    with store._connection() as connection:
        member_count = connection.execute(
            "SELECT COUNT(*) AS count FROM match_room_members WHERE participant_id = ?",
            ("same-room-user",),
        ).fetchone()["count"]
    assert member_count == 1


def test_concurrent_duplicate_join_resolves_to_one_session(client):
    store = client.app.state.store
    parsed = EmotionProfile.model_validate(payload("x")["profile"])
    store.join_match("candidate-a", MatchMode.ONE_TO_ONE, parsed)
    with ThreadPoolExecutor(max_workers=2) as executor:
        results = list(executor.map(lambda _: store.join_match("same-user", MatchMode.ONE_TO_ONE, parsed), range(2)))
    assert results[0]["target_id"] == results[1]["target_id"]


def test_demo_match_is_disclosed_and_uses_one_or_three_simulated_members(client):
    one = client.post("/v1/demo/matches", json=payload("demo-one", "one_to_one"))
    assert one.status_code == 200 and one.json()["demo_mode"] is True
    one_state = client.app.state.store.chat_join(one.json()["target_id"], "demo-one")
    assert len([member for member in one_state["members"] if member["identity_type"] == "ai_simulated"]) == 1

    room = client.post("/v1/demo/matches", json=payload("demo-room", "room"))
    assert room.status_code == 200 and room.json()["demo_mode"] is True
    room_state = client.app.state.store.chat_join(room.json()["target_id"], "demo-room")
    simulated = [member for member in room_state["members"] if member["identity_type"] == "ai_simulated"]
    assert len(simulated) == 3
    assert all(member["nickname"].startswith("AI 模拟用户") for member in simulated)
