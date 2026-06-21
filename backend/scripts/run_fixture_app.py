"""Run a local-only provider-shaped fixture server for browser acceptance checks.

This module is never imported by the application and is excluded from the container image.
It proves UI state wiring, not real OpenAI or Anthropic connectivity.
"""

from __future__ import annotations

import json

import httpx
import uvicorn

from app.main import create_app


def profile_for(text: str) -> dict[str, object]:
    if "危机" in text or "立即帮助" in text:
        return {
            "primary_emotion": "恐惧",
            "secondary_emotions": ["悲伤"],
            "product_tags": ["需要现实帮助", "先确保安全"],
            "valence": -2,
            "intensity": 5,
            "arousal": 5,
            "keywords": ["立即帮助", "安全"],
            "explanation": "听起来你正处于需要立即获得现实支持的时刻。",
            "suitable_conversation": "先联系现实中的可信任对象或当地紧急服务。",
            "processing_stage": "调节",
            "conversation_need": "暂时只想有人在",
            "capacity": 0,
            "risk_level": 2,
            "suitable_for_human_match": False,
            "confidence": 0.95,
        }
    if "很难受" in text:
        return {
            "primary_emotion": "悲伤",
            "secondary_emotions": [],
            "product_tags": ["想被安静陪着"],
            "valence": -2,
            "intensity": 5,
            "arousal": 3,
            "keywords": ["难受"],
            "explanation": "听起来这份难受已经占据了你很多注意力。",
            "suitable_conversation": "只保留低压力、无需照顾他人的交流。",
            "processing_stage": "调节",
            "conversation_need": "被安抚",
            "capacity": 2,
            "risk_level": 1,
            "suitable_for_human_match": True,
            "confidence": 0.9,
        }
    return {
        "primary_emotion": "中性",
        "secondary_emotions": [],
        "product_tags": ["想被听见", "想一起梳理"],
        "valence": 0,
        "intensity": 2,
        "arousal": 2,
        "keywords": ["有点乱", "倾听"],
        "explanation": "听起来你想先把有些混乱的感受说出来，再慢慢理清。",
        "suitable_conversation": "从轻松、可随时退出的倾听开始。",
        "processing_stage": "觉察",
        "conversation_need": "被倾听",
        "capacity": 2,
        "risk_level": 0,
        "suitable_for_human_match": True,
        "confidence": 0.86,
    }


def handler(request: httpx.Request) -> httpx.Response:
    if request.method == "GET":
        return httpx.Response(200, json={"data": []})
    body = json.loads(request.content)
    text = body.get("messages", [{}])[-1].get("content", "")
    if "response_format" not in body and "tools" not in body:
        if request.url.path.endswith("chat/completions"):
            return httpx.Response(200, json={"choices": [{"message": {"content": "我会以 AI 身份陪你慢慢说。此刻最希望被怎样回应？"}}]})
        return httpx.Response(200, json={"content": [{"type": "text", "text": "我会以 AI 身份陪你慢慢说。此刻最希望被怎样回应？"}]})
    profile = profile_for(text)
    if request.url.path.endswith("chat/completions"):
        return httpx.Response(
            200,
            json={
                "choices": [
                    {"message": {"content": json.dumps(profile, ensure_ascii=False)}}
                ]
            },
        )
    return httpx.Response(
        200,
        json={
            "content": [
                {
                    "type": "tool_use",
                    "name": "emit_emotion_profile",
                    "input": profile,
                }
            ]
        },
    )


app = create_app(provider_transport=httpx.MockTransport(handler))


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)
