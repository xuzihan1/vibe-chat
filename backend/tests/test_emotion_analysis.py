import httpx
import pytest
from fastapi.testclient import TestClient

from app.main import create_app
from app.models import EmotionProfile
from app.providers import _profile_schema
from app.safety import enforce_safety


def test_strict_profile_schema_requires_every_property_and_has_no_defaults():
    schema = _profile_schema()
    assert set(schema["required"]) == set(schema["properties"])
    assert schema["additionalProperties"] is False
    assert '"default"' not in __import__("json").dumps(schema)


@pytest.mark.parametrize("provider", ["openai", "anthropic"])
def test_both_provider_shapes_produce_the_same_contract(client, provider):
    response = client.post(
        "/v1/emotions/analyze",
        json={
            "provider": provider,
            "api_key": "valid-key",
            "base_url": f"https://{provider}.test/v1",
            "model": f"{provider}-test-model",
            "operation_id": f"analysis-{provider}",
            "text": "今天有点乱，想找个人听我说说。",
            "match_mode": "one_to_one",
        },
    )
    assert response.status_code == 200
    body = response.json()
    assert body["profile"]["primary_emotion"] == "中性"
    assert body["capacity_prompt_allowed"] is True
    assert body["human_match_allowed"] is True
    assert "valid-key" not in response.text
    assert "今天有点乱" not in response.text


@pytest.mark.parametrize(
    ("risk", "capacity", "human", "route", "capacity_prompt"),
    [
        (0, 3, True, "standard", True),
        (1, 0, True, "low_pressure", False),
        (2, 0, False, "safety", False),
    ],
)
def test_deterministic_risk_matrix(risk, capacity, human, route, capacity_prompt):
    raw = {
        "primary_emotion": "悲伤",
        "secondary_emotions": [],
        "product_tags": ["想被听见"],
        "valence": -2 if risk else 0,
        "intensity": 5 if risk else 2,
        "arousal": 4 if risk else 2,
        "keywords": ["难受"],
        "explanation": "听起来你正在经历很强烈的难受。",
        "suitable_conversation": "采用低压力且可随时退出的交流。",
        "processing_stage": "调节",
        "conversation_need": "被安抚",
        "capacity": 3,
        "risk_level": risk,
        "suitable_for_human_match": True,
        "confidence": 0.9,
    }
    decision = enforce_safety(EmotionProfile.model_validate(raw))
    assert decision.profile.capacity == capacity
    assert decision.human_match_allowed is human
    assert decision.route == route
    assert decision.capacity_prompt_allowed is capacity_prompt


def test_invalid_provider_contract_stops_without_fake_profile(settings):
    def handler(_: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json={"choices": [{"message": {"content": "{}"}}]})

    app = create_app(settings, provider_transport=httpx.MockTransport(handler))
    with TestClient(app) as client:
        response = client.post(
            "/v1/emotions/analyze",
            json={
                "provider": "openai",
                "api_key": "valid-key",
                "base_url": "https://openai.test/v1",
                "model": "openai-test-model",
                "operation_id": "invalid-contract",
                "text": "测试文本",
                "match_mode": "room",
            },
        )
    assert response.status_code == 502
    assert response.json()["code"] == "AI_CONTRACT_INVALID"
    assert "profile" not in response.json()


@pytest.mark.parametrize("length", [0, 501])
def test_text_boundary_rejects_out_of_range(client, length):
    response = client.post(
        "/v1/emotions/analyze",
        json={
            "provider": "openai",
            "api_key": "valid-key",
            "base_url": "https://openai.test/v1",
            "model": "openai-test-model",
            "operation_id": "boundary",
            "text": "情" * length,
            "match_mode": "one_to_one",
        },
    )
    assert response.status_code == 422
