from __future__ import annotations

from dataclasses import dataclass
import json
from typing import Any

import httpx

from .config import Settings
from .models import EmotionProfile, Provider


class ProviderConfigurationError(Exception):
    """The supplied credential was rejected without exposing provider details."""


class ProviderUnavailableError(Exception):
    """The provider could not complete a connection test."""

    def __init__(self, kind: str = "upstream", status_code: int | None = None, detail: str | None = None) -> None:
        super().__init__(kind)
        self.kind = kind
        self.status_code = status_code
        self.detail = detail


def safe_provider_error_detail(response: httpx.Response, api_key: str) -> str | None:
    try:
        payload = response.json()
        detail = payload.get("error", {}).get("message") or payload.get("message")
        if not isinstance(detail, str):
            return None
        return detail.replace(api_key, "[redacted]")[:240]
    except (ValueError, TypeError, AttributeError):
        return None


class ProviderContractError(Exception):
    """The provider response did not satisfy IF-003."""


@dataclass(frozen=True)
class ProviderTarget:
    url: str
    headers: dict[str, str]


def provider_endpoint(base_url: str, resource: str) -> str:
    base = base_url.rstrip("/")
    prefix = base if base.endswith("/v1") else f"{base}/v1"
    return f"{prefix}/{resource.lstrip('/')}"


def build_target(provider: Provider, api_key: str, base_url: str) -> ProviderTarget:
    if provider is Provider.OPENAI:
        return ProviderTarget(
            url=provider_endpoint(base_url, "models"),
            headers={"Authorization": f"Bearer {api_key}"},
        )
    return ProviderTarget(
        url=provider_endpoint(base_url, "models"),
        headers={"x-api-key": api_key, "anthropic-version": "2023-06-01"},
    )


async def test_provider_connection(
    provider: Provider,
    api_key: str,
    base_url: str,
    model: str,
    settings: Settings,
    *,
    transport: httpx.AsyncBaseTransport | None = None,
) -> None:
    if provider is Provider.OPENAI:
        target = ProviderTarget(provider_endpoint(base_url, "chat/completions"), {"Authorization": f"Bearer {api_key}"})
        body = {"model": model, "messages": [{"role": "user", "content": "Reply with exactly: OK"}]}
    else:
        target = ProviderTarget(provider_endpoint(base_url, "messages"), {"x-api-key": api_key, "anthropic-version": "2023-06-01"})
        body = {"model": model, "max_tokens": 16, "messages": [{"role": "user", "content": "Reply with exactly: OK"}]}
    try:
        async with httpx.AsyncClient(
            timeout=settings.provider_timeout_seconds,
            transport=transport,
        ) as client:
            response = await client.post(target.url, headers=target.headers, json=body)
    except (httpx.TimeoutException, httpx.NetworkError) as exc:
        raise ProviderUnavailableError("network") from exc

    if response.status_code in {401, 403}:
        raise ProviderConfigurationError
    if response.status_code >= 400:
        raise ProviderUnavailableError("http", response.status_code, safe_provider_error_detail(response, api_key))


SYSTEM_PROMPT = """You convert one user-authored Chinese emotion statement into a constrained
emotion profile. This is not a diagnosis. Use only the supplied enums and numeric ranges.
Risk 2 means explicit self-harm, suicide, violence, or severe loss-of-control crisis signals.
Risk 1 means strong negative emotion without an explicit crisis. Risk 0 is all other cases.
Never assume unchosen capacity is high. Product tags are gentle display labels only.
Return only the requested structured object."""


def _profile_schema() -> dict[str, Any]:
    def normalize(node: Any) -> Any:
        if isinstance(node, dict):
            normalized = {key: normalize(value) for key, value in node.items() if key != "default"}
            properties = normalized.get("properties")
            if isinstance(properties, dict):
                normalized["required"] = list(properties.keys())
                normalized["additionalProperties"] = False
            return normalized
        if isinstance(node, list):
            return [normalize(item) for item in node]
        return node

    return normalize(EmotionProfile.model_json_schema())


def _openai_payload(text: str, model: str) -> dict[str, Any]:
    return {
        "model": model,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": text},
        ],
        "response_format": {
            "type": "json_schema",
            "json_schema": {
                "name": "emotion_profile",
                "strict": True,
                "schema": _profile_schema(),
            },
        },
    }


def _anthropic_payload(text: str, model: str) -> dict[str, Any]:
    return {
        "model": model,
        "max_tokens": 1200,
        "system": SYSTEM_PROMPT,
        "messages": [{"role": "user", "content": text}],
        "tools": [
            {
                "name": "emit_emotion_profile",
                "description": "Return the complete constrained emotion profile.",
                "input_schema": _profile_schema(),
            }
        ],
        "tool_choice": {"type": "tool", "name": "emit_emotion_profile"},
    }


def _parse_profile(provider: Provider, payload: dict[str, Any]) -> EmotionProfile:
    try:
        if provider is Provider.OPENAI:
            raw = payload["choices"][0]["message"]["content"]
            data = json.loads(raw)
        else:
            block = next(
                item
                for item in payload["content"]
                if item.get("type") == "tool_use"
                and item.get("name") == "emit_emotion_profile"
            )
            data = block["input"]
        return EmotionProfile.model_validate(data)
    except (KeyError, IndexError, StopIteration, TypeError, ValueError) as exc:
        raise ProviderContractError from exc


async def analyze_emotion(
    provider: Provider,
    api_key: str,
    text: str,
    base_url: str,
    model: str,
    settings: Settings,
    *,
    transport: httpx.AsyncBaseTransport | None = None,
) -> EmotionProfile:
    if provider is Provider.OPENAI:
        url = provider_endpoint(base_url, "chat/completions")
        headers = {"Authorization": f"Bearer {api_key}"}
        body = _openai_payload(text, model)
    else:
        url = provider_endpoint(base_url, "messages")
        headers = {"x-api-key": api_key, "anthropic-version": "2023-06-01"}
        body = _anthropic_payload(text, model)

    try:
        async with httpx.AsyncClient(
            timeout=settings.provider_timeout_seconds,
            transport=transport,
        ) as client:
            response = await client.post(url, headers=headers, json=body)
    except (httpx.TimeoutException, httpx.NetworkError) as exc:
        raise ProviderUnavailableError("network") from exc

    if response.status_code in {401, 403}:
        raise ProviderConfigurationError
    if response.status_code >= 400:
        raise ProviderUnavailableError("http", response.status_code, safe_provider_error_detail(response, api_key))
    try:
        return _parse_profile(provider, response.json())
    except json.JSONDecodeError as exc:
        raise ProviderContractError from exc


async def generate_text(
    provider: Provider,
    api_key: str,
    system: str,
    message: str,
    base_url: str,
    model: str,
    settings: Settings,
    *,
    transport: httpx.AsyncBaseTransport | None = None,
) -> str:
    if provider is Provider.OPENAI:
        url = provider_endpoint(base_url, "chat/completions")
        headers = {"Authorization": f"Bearer {api_key}"}
        body = {"model": model, "messages": [{"role": "system", "content": system}, {"role": "user", "content": message}], "max_completion_tokens": 300}
    else:
        url = provider_endpoint(base_url, "messages")
        headers = {"x-api-key": api_key, "anthropic-version": "2023-06-01"}
        body = {"model": model, "max_tokens": 300, "system": system, "messages": [{"role": "user", "content": message}]}
    try:
        async with httpx.AsyncClient(timeout=settings.provider_timeout_seconds, transport=transport) as client:
            response = await client.post(url, headers=headers, json=body)
    except (httpx.TimeoutException, httpx.NetworkError) as exc:
        raise ProviderUnavailableError("network") from exc
    if response.status_code in {401, 403}:
        raise ProviderConfigurationError
    if response.status_code >= 400:
        raise ProviderUnavailableError("http", response.status_code, safe_provider_error_detail(response, api_key))
    try:
        data = response.json()
        text = data["choices"][0]["message"]["content"] if provider is Provider.OPENAI else next(block["text"] for block in data["content"] if block.get("type") == "text")
        if not isinstance(text, str) or not text.strip():
            raise ValueError
        return text.strip()[:800]
    except (KeyError, IndexError, StopIteration, TypeError, ValueError, json.JSONDecodeError) as exc:
        raise ProviderContractError from exc
