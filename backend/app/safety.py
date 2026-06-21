from __future__ import annotations

from dataclasses import dataclass

from .models import EmotionProfile, RiskLevel


@dataclass(frozen=True)
class SafetyDecision:
    profile: EmotionProfile
    low_confidence: bool
    capacity_prompt_allowed: bool
    human_match_allowed: bool
    route: str


def enforce_safety(profile: EmotionProfile) -> SafetyDecision:
    update: dict[str, object] = {}
    if profile.risk_level >= RiskLevel.STRONG_NEGATIVE:
        update["capacity"] = 0
    # Product safety is deterministic: only an explicit crisis blocks every
    # human route. Do not let an inconsistent model boolean block low-risk users.
    update["suitable_for_human_match"] = profile.risk_level != RiskLevel.CRISIS

    safe_profile = profile.model_copy(update=update)
    low_confidence = safe_profile.confidence < 0.55
    if safe_profile.risk_level == RiskLevel.CRISIS:
        route = "safety"
    elif safe_profile.risk_level == RiskLevel.STRONG_NEGATIVE:
        route = "low_pressure"
    else:
        route = "standard"

    return SafetyDecision(
        profile=safe_profile,
        low_confidence=low_confidence,
        capacity_prompt_allowed=safe_profile.risk_level == RiskLevel.LOW,
        human_match_allowed=(
            safe_profile.risk_level != RiskLevel.CRISIS
            and safe_profile.suitable_for_human_match
        ),
        route=route,
    )
