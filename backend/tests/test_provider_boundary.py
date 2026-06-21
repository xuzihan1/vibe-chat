import logging

import pytest

from app.providers import provider_endpoint


def test_custom_base_url_normalizes_optional_v1():
    assert provider_endpoint("https://gateway.test", "chat/completions") == "https://gateway.test/v1/chat/completions"
    assert provider_endpoint("https://gateway.test/v1", "chat/completions") == "https://gateway.test/v1/chat/completions"


@pytest.mark.parametrize("provider", ["openai", "anthropic"])
def test_valid_provider_key_uses_shared_contract(client, provider):
    response = client.post(
        "/v1/providers/test",
        json={"provider": provider, "api_key": "valid-key", "base_url": f"https://{provider}.test/v1", "model": f"{provider}-model", "operation_id": "op-1"},
    )
    assert response.status_code == 200
    assert response.json() == {"provider": provider, "status": "connected"}
    assert "valid-key" not in response.text


@pytest.mark.parametrize("provider", ["openai", "anthropic"])
def test_invalid_key_returns_stable_safe_error(client, provider):
    response = client.post(
        "/v1/providers/test",
        json={"provider": provider, "api_key": "marked-secret", "base_url": f"https://{provider}.test/v1", "model": f"{provider}-model", "operation_id": "op-2"},
    )
    assert response.status_code == 400
    assert response.json()["code"] == "PROVIDER_CONFIGURATION_INVALID"
    assert "marked-secret" not in response.text
    assert "credential rejected" not in response.text


def test_request_logging_does_not_capture_body_or_key(client, caplog):
    caplog.set_level(logging.INFO, logger="vibechat")
    client.post(
        "/v1/providers/test",
        json={"provider": "openai", "api_key": "marked-secret", "base_url": "https://openai.test/v1", "model": "openai-model", "operation_id": "op-3"},
    )
    rendered = "\n".join(record.getMessage() for record in caplog.records)
    assert "marked-secret" not in rendered
    assert "api_key" not in rendered
