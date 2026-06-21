from test_match_api import payload


def request(kind: str, round_number: int = 0):
    return {
        "provider": "openai", "api_key": "valid-key", "base_url": "https://openai.test/v1", "model": "openai-test-model", "profile": payload("ai")["profile"],
        "match_mode": "one_to_one", "message": "", "round": round_number, "source": kind,
    }


def test_prechat_caps_at_three_and_companion_discloses_identity(client):
    prechat = client.post("/v1/ai/prechat", json=request("prechat", 2))
    assert prechat.status_code == 200
    assert prechat.json()["round"] == 3 and prechat.json()["complete"] is True
    companion = client.post("/v1/ai/companion", json=request("companion"))
    assert companion.status_code == 200
    assert companion.json()["identity_type"] == "ai_companion"


def test_demo_requires_explicit_endpoint_and_is_always_disclosed(client):
    demo = client.post("/v1/ai/demo", json=request("demo"))
    assert demo.status_code == 200
    assert demo.json()["identity_type"] == "ai_simulated"
