from pathlib import Path

import httpx
import pytest
from fastapi.testclient import TestClient

from app.config import Settings
from app.main import create_app


@pytest.fixture
def settings(tmp_path: Path) -> Settings:
    return Settings(
        database_path=tmp_path / "runtime.sqlite3",
        allowed_origins=frozenset({"http://localhost:3000"}),
        openai_base_url="https://openai.test",
        anthropic_base_url="https://anthropic.test",
        provider_timeout_seconds=1,
        openai_model="openai-test-model",
        anthropic_model="anthropic-test-model",
    )


@pytest.fixture
def transport() -> httpx.MockTransport:
    def handler(request: httpx.Request) -> httpx.Response:
        credential = request.headers.get("authorization") or request.headers.get("x-api-key")
        if credential not in {"Bearer valid-key", "valid-key"}:
            return httpx.Response(401, json={"error": {"message": "credential rejected"}})
        if request.method == "GET":
            return httpx.Response(200, json={"data": []})
        request_body = __import__("json").loads(request.content)
        if request_body.get("messages", [{}])[-1].get("content") == "Reply with exactly: OK":
            assert "max_completion_tokens" not in request_body
        if "response_format" not in request_body and "tools" not in request_body:
            if request.url.path.endswith("chat/completions"):
                return httpx.Response(200, json={"choices": [{"message": {"content": "这是明确披露的 AI 回应。"}}]})
            return httpx.Response(200, json={"content": [{"type": "text", "text": "这是明确披露的 AI 回应。"}]})
        profile = {
            "primary_emotion": "中性",
            "secondary_emotions": [],
            "product_tags": ["想被听见"],
            "valence": 0,
            "intensity": 2,
            "arousal": 2,
            "keywords": ["此刻"],
            "explanation": "我可能还没有完全理解，但听起来你想先说一说。",
            "suitable_conversation": "先从轻松、可随时退出的交流开始。",
            "processing_stage": "觉察",
            "conversation_need": "被倾听",
            "capacity": 2,
            "risk_level": 0,
            "suitable_for_human_match": True,
            "confidence": 0.8,
        }
        if request.url.path.endswith("chat/completions"):
            return httpx.Response(
                200, json={"choices": [{"message": {"content": __import__("json").dumps(profile, ensure_ascii=False)}}]}
            )
        return httpx.Response(
            200,
            json={"content": [{"type": "tool_use", "name": "emit_emotion_profile", "input": profile}]},
        )

    return httpx.MockTransport(handler)


@pytest.fixture
def client(settings: Settings, transport: httpx.MockTransport):
    app = create_app(settings, provider_transport=transport)
    with TestClient(app) as test_client:
        yield test_client
