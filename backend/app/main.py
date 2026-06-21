from __future__ import annotations

import logging
from contextlib import asynccontextmanager
from uuid import uuid4

import httpx
from fastapi import FastAPI, Request, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from .config import Settings
from .chat import ChatCoordinator
from .models import (
    EmotionAnalysisRequest,
    EmotionAnalysisResponse,
    AIConversationRequest,
    AIConversationResponse,
    ErrorResponse,
    MatchJoinRequest,
    MatchJoinResponse,
    MatchMode,
    MatchStatusResponse,
    ProviderTestRequest,
    ProviderTestResponse,
)
from .providers import (
    ProviderContractError,
    ProviderConfigurationError,
    ProviderUnavailableError,
    analyze_emotion,
    generate_text,
    test_provider_connection,
)
from .realtime import RealtimeCoordinator
from .safety import enforce_safety
from .store import RuntimeStore

logger = logging.getLogger("vibechat")


def create_app(
    settings: Settings | None = None,
    *,
    provider_transport: httpx.AsyncBaseTransport | None = None,
) -> FastAPI:
    active_settings = settings or Settings.from_env()
    store = RuntimeStore(active_settings.database_path)
    coordinator = RealtimeCoordinator(store)
    chat = ChatCoordinator(store)

    @asynccontextmanager
    async def lifespan(_: FastAPI):
        store.migrate_and_clear_stale_runtime()
        yield

    app = FastAPI(title="VibeChat API", version="0.1.0", lifespan=lifespan)
    app.state.settings = active_settings
    app.state.store = store
    app.state.coordinator = coordinator
    app.state.chat = chat
    app.add_middleware(
        CORSMiddleware,
        allow_origins=list(active_settings.allowed_origins),
        allow_credentials=False,
        allow_methods=["GET", "POST", "DELETE"],
        allow_headers=["content-type"],
    )

    @app.middleware("http")
    async def safe_request_log(request: Request, call_next):
        correlation_id = request.headers.get("x-correlation-id", str(uuid4()))[:80]
        response = await call_next(request)
        logger.info(
            "request method=%s path=%s status=%s correlation_id=%s",
            request.method,
            request.url.path,
            response.status_code,
            correlation_id,
        )
        response.headers["x-correlation-id"] = correlation_id
        return response

    @app.get("/health")
    async def health() -> dict[str, str]:
        return {"status": "ok"}

    @app.post(
        "/v1/providers/test",
        response_model=ProviderTestResponse,
        responses={400: {"model": ErrorResponse}, 503: {"model": ErrorResponse}},
    )
    async def provider_test(payload: ProviderTestRequest):
        api_key = payload.api_key.get_secret_value()
        try:
            await test_provider_connection(
                payload.provider,
                api_key,
                payload.base_url,
                payload.model,
                active_settings,
                transport=provider_transport,
            )
        except ProviderConfigurationError:
            return JSONResponse(
                status_code=400,
                content={
                    "code": "PROVIDER_CONFIGURATION_INVALID",
                    "message": "连接未通过，请检查所选服务与 API Key。",
                },
            )
        except ProviderUnavailableError as exc:
            if exc.kind == "network":
                safe_message = "无法连接 Base URL：请求超时、TLS 或网络不可达。"
            elif exc.status_code == 400:
                safe_message = f"上游拒绝了测试请求（HTTP 400）：{exc.detail or '请检查 Model 或接口兼容性。'}"
            elif exc.status_code == 404:
                safe_message = "Base URL 对应的接口不存在（HTTP 404）。"
            elif exc.status_code == 429:
                safe_message = "上游返回频率或额度限制（HTTP 429）。"
            else:
                safe_message = f"上游服务返回 HTTP {exc.status_code or 503}。"
            return JSONResponse(
                status_code=503,
                content={
                    "code": "PROVIDER_UNAVAILABLE",
                    "message": safe_message,
                },
            )
        finally:
            api_key = ""
        return ProviderTestResponse(provider=payload.provider, status="connected")

    @app.post(
        "/v1/emotions/analyze",
        response_model=EmotionAnalysisResponse,
        responses={400: {"model": ErrorResponse}, 502: {"model": ErrorResponse}, 503: {"model": ErrorResponse}},
    )
    async def emotion_analysis(payload: EmotionAnalysisRequest):
        api_key = payload.api_key.get_secret_value()
        try:
            profile = await analyze_emotion(
                payload.provider,
                api_key,
                payload.text,
                payload.base_url,
                payload.model,
                active_settings,
                transport=provider_transport,
            )
            decision = enforce_safety(profile)
        except ProviderConfigurationError:
            return JSONResponse(
                status_code=400,
                content={
                    "code": "PROVIDER_CONFIGURATION_INVALID",
                    "message": "连接未通过，请检查所选服务与 API Key。",
                },
            )
        except ProviderContractError:
            return JSONResponse(
                status_code=502,
                content={
                    "code": "AI_CONTRACT_INVALID",
                    "message": "这次理解没有形成完整结果，请重试。",
                },
            )
        except ProviderUnavailableError as exc:
            if exc.kind == "network":
                safe_message = "理解请求无法连接上游：请求超时、TLS 或网络不可达。"
            elif exc.status_code == 400:
                safe_message = f"上游拒绝了理解请求（HTTP 400）：{exc.detail or '请检查 Model 或结构化输出兼容性。'}"
            elif exc.status_code == 429:
                safe_message = "上游返回频率或额度限制（HTTP 429）。"
            else:
                safe_message = f"理解请求的上游返回 HTTP {exc.status_code or 503}。"
            return JSONResponse(
                status_code=503,
                content={
                    "code": "PROVIDER_UNAVAILABLE",
                    "message": safe_message,
                },
            )
        finally:
            api_key = ""

        return EmotionAnalysisResponse(
            profile=decision.profile,
            match_mode=payload.match_mode,
            low_confidence=decision.low_confidence,
            capacity_prompt_allowed=decision.capacity_prompt_allowed,
            human_match_allowed=decision.human_match_allowed,
            route=decision.route,
        )

    @app.post("/v1/matches/join", response_model=MatchJoinResponse)
    async def join_match(payload: MatchJoinRequest):
        if int(payload.profile.risk_level) == 2 or not payload.profile.suitable_for_human_match:
            return JSONResponse(status_code=409, content={"code": "HUMAN_MATCH_BLOCKED", "message": "当前状态不能进入真人匹配。"})
        result = store.join_match(payload.participant_id, payload.match_mode, payload.profile)
        return MatchJoinResponse(match_mode=payload.match_mode, **result)

    @app.get("/v1/matches/{participant_id}", response_model=MatchStatusResponse)
    async def match_status(participant_id: str):
        result = store.match_status(participant_id)
        if result is None:
            return JSONResponse(status_code=404, content={"code": "MATCH_NOT_FOUND", "message": "当前没有进行中的匹配。"})
        mode = MatchMode(result.pop("mode", MatchMode.ROOM.value if str(result.get("target_id", "")).startswith("room-") else MatchMode.ONE_TO_ONE.value))
        return MatchStatusResponse(match_mode=mode, **result)

    @app.delete("/v1/matches/{participant_id}", status_code=204)
    async def leave_match(participant_id: str):
        store.leave_match(participant_id)

    @app.post("/v1/demo/matches", response_model=MatchJoinResponse)
    async def create_demo_match(payload: MatchJoinRequest):
        if int(payload.profile.risk_level) == 2 or not payload.profile.suitable_for_human_match:
            return JSONResponse(status_code=409, content={"code": "DEMO_MATCH_BLOCKED", "message": "安全路径下不能创建模拟真人匹配。"})
        result = store.create_demo_match(payload.participant_id, payload.match_mode)
        return MatchJoinResponse(match_mode=payload.match_mode, **result)

    @app.post("/v1/ai/prechat", response_model=AIConversationResponse)
    async def ai_prechat(payload: AIConversationRequest):
        api_key = payload.api_key.get_secret_value()
        try:
            profile = payload.profile
            if payload.message.strip():
                profile = await analyze_emotion(payload.provider, api_key, payload.message, payload.base_url, payload.model, active_settings, transport=provider_transport)
            decision = enforce_safety(profile)
            complete = payload.round >= 2 or int(decision.profile.risk_level) >= 1
            system = "你是 VibeChat 的轻量预聊助手。只问一个低压力问题；若已到第三轮或情绪强烈，只给一句收敛建议。不得诊断。"
            reply = await generate_text(payload.provider, api_key, system, payload.message or decision.profile.explanation, payload.base_url, payload.model, active_settings, transport=provider_transport)
            return AIConversationResponse(reply=reply, profile=decision.profile, route=decision.route, round=min(payload.round + 1, 3), complete=complete, identity_type="ai_prechat")
        except (ProviderUnavailableError, ProviderContractError):
            return JSONResponse(status_code=503, content={"code": "AI_UNAVAILABLE", "message": "AI 暂时无法继续，预聊已停在当前轮次。"})
        finally:
            api_key = ""

    @app.post("/v1/ai/companion", response_model=AIConversationResponse)
    async def ai_companion(payload: AIConversationRequest):
        api_key = payload.api_key.get_secret_value()
        try:
            system = "你是明确披露身份的 AI 陪伴者。用简短、温和、不诊断的中文回应；不得声称是真人、专业救援或唯一帮助。"
            reply = await generate_text(payload.provider, api_key, system, payload.message or payload.profile.explanation, payload.base_url, payload.model, active_settings, transport=provider_transport)
            decision = enforce_safety(payload.profile)
            return AIConversationResponse(reply=reply, profile=decision.profile, route=decision.route, round=payload.round, complete=False, identity_type="ai_companion")
        except (ProviderUnavailableError, ProviderContractError):
            return JSONResponse(status_code=503, content={"code": "AI_UNAVAILABLE", "message": "AI 陪伴暂时不可用；现实求助选项仍然有效。"})
        finally:
            api_key = ""

    @app.post("/v1/ai/demo", response_model=AIConversationResponse)
    async def ai_demo(payload: AIConversationRequest):
        api_key = payload.api_key.get_secret_value()
        try:
            system = "你是演示模式中的 AI 模拟用户。输出一条自然、简短的聊天消息，不得声称是真人。"
            reply = await generate_text(payload.provider, api_key, system, payload.message or "请生成一条演示消息", payload.base_url, payload.model, active_settings, transport=provider_transport)
            decision = enforce_safety(payload.profile)
            return AIConversationResponse(reply=reply, profile=decision.profile, route=decision.route, round=payload.round, complete=False, identity_type="ai_simulated")
        except (ProviderUnavailableError, ProviderContractError):
            return JSONResponse(status_code=503, content={"code": "AI_UNAVAILABLE", "message": "AI 模拟用户生成失败，未创建假消息。"})
        finally:
            api_key = ""

    @app.websocket("/ws/probe")
    async def websocket_probe(websocket: WebSocket, connection_id: str):
        origin = websocket.headers.get("origin")
        if origin not in active_settings.allowed_origins:
            await websocket.close(code=4403, reason="origin_not_allowed")
            return
        if not 1 <= len(connection_id) <= 80:
            await websocket.close(code=4400, reason="invalid_connection_id")
            return
        await websocket.accept()
        await coordinator.register(connection_id, websocket)
        await websocket.send_json(
            {"type": "connected", "connection_id": connection_id, "protocol": "v1"}
        )
        try:
            while True:
                message = await websocket.receive_json()
                if message.get("type") != "probe_message":
                    await websocket.send_json(
                        {"type": "error", "code": "UNKNOWN_COMMAND"}
                    )
                    continue
                command_id = message.get("command_id")
                text = (message.get("payload") or {}).get("text")
                if not isinstance(command_id, str) or not 1 <= len(command_id) <= 80:
                    await websocket.send_json(
                        {"type": "error", "code": "INVALID_COMMAND"}
                    )
                    continue
                if not isinstance(text, str) or not 1 <= len(text) <= 500:
                    await websocket.send_json(
                        {"type": "error", "code": "INVALID_MESSAGE"}
                    )
                    continue
                event = await coordinator.publish(connection_id, command_id, text)
                if event.get("type") == "error":
                    await websocket.send_json(event)
        except WebSocketDisconnect:
            pass
        finally:
            await coordinator.unregister(connection_id, websocket)

    @app.websocket("/ws/chat")
    async def websocket_chat(websocket: WebSocket, session_id: str, participant_id: str):
        if websocket.headers.get("origin") not in active_settings.allowed_origins:
            await websocket.close(code=4403, reason="origin_not_allowed")
            return
        await websocket.accept()
        try:
            state = await chat.join(session_id, participant_id, websocket)
        except PermissionError:
            await websocket.close(code=4404, reason="session_not_found")
            return
        await websocket.send_json({"type": "chat_ready", **state})
        try:
            while True:
                message = await websocket.receive_json()
                if message.get("type") != "send_message":
                    await websocket.send_json({"type": "error", "code": "UNKNOWN_COMMAND"})
                    continue
                command_id = message.get("command_id")
                body = (message.get("payload") or {}).get("text")
                if not isinstance(command_id, str) or not 1 <= len(command_id) <= 80 or not isinstance(body, str) or not 1 <= len(body) <= 500:
                    await websocket.send_json({"type": "error", "code": "INVALID_MESSAGE", "message": "消息需为 1–500 个字符。"})
                    continue
                event = await chat.send(session_id, participant_id, command_id, body)
                if event.get("type") == "error":
                    await websocket.send_json(event)
        except WebSocketDisconnect:
            pass
        finally:
            await chat.leave(session_id, participant_id, websocket)

    return app


app = create_app()
