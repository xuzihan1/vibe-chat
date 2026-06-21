from enum import IntEnum, StrEnum

from urllib.parse import urlsplit

from pydantic import BaseModel, ConfigDict, Field, SecretStr, field_validator, model_validator


def validate_provider_base_url(value: str) -> str:
    normalized = value.strip().rstrip("/")
    parsed = urlsplit(normalized)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc or parsed.username or parsed.password or parsed.query or parsed.fragment:
        raise ValueError("invalid provider Base URL")
    return normalized


class Provider(StrEnum):
    OPENAI = "openai"
    ANTHROPIC = "anthropic"


class MatchMode(StrEnum):
    ONE_TO_ONE = "one_to_one"
    ROOM = "room"


class BaseEmotion(StrEnum):
    JOY = "高兴"
    LIKING = "喜好"
    SADNESS = "悲伤"
    ANGER = "愤怒"
    DISGUST = "厌恶"
    SURPRISE = "惊讶"
    FEAR = "恐惧"
    APPROVAL = "认可"
    GRATITUDE = "感谢"
    COMPLAINT = "抱怨"
    FORMAL_COMPLAINT = "投诉"
    NEUTRAL = "中性"


class ProcessingStage(StrEnum):
    AWARENESS = "觉察"
    NAMING = "命名"
    REGULATION = "调节"
    UNDERSTANDING = "理解"
    ACTION = "行动"


class ConversationNeed(StrEnum):
    LISTENED = "被倾听"
    UNDERSTOOD = "被理解"
    SOOTHED = "被安抚"
    SORT_TOGETHER = "一起梳理"
    NEW_PERSPECTIVE = "换个角度看问题"
    ACTION_ADVICE = "获得行动建议"
    LIGHT_CHAT = "轻松聊聊"
    QUIET_COMPANY = "暂时只想有人在"


class RiskLevel(IntEnum):
    LOW = 0
    STRONG_NEGATIVE = 1
    CRISIS = 2


class EmotionProfile(BaseModel):
    model_config = ConfigDict(extra="forbid", use_enum_values=True)

    primary_emotion: BaseEmotion
    secondary_emotions: list[BaseEmotion] = Field(default_factory=list, max_length=2)
    product_tags: list[str] = Field(default_factory=list, max_length=3)
    valence: int = Field(ge=-2, le=2)
    intensity: int = Field(ge=1, le=5)
    arousal: int = Field(ge=1, le=5)
    keywords: list[str] = Field(min_length=1, max_length=6)
    explanation: str = Field(min_length=1, max_length=240)
    suitable_conversation: str = Field(min_length=1, max_length=160)
    processing_stage: ProcessingStage
    conversation_need: ConversationNeed
    capacity: int = Field(ge=0, le=3)
    risk_level: RiskLevel
    suitable_for_human_match: bool
    confidence: float = Field(ge=0, le=1)

    @model_validator(mode="after")
    def validate_unique_labels(self) -> "EmotionProfile":
        labels = [self.primary_emotion, *self.secondary_emotions]
        if len(set(labels)) != len(labels):
            raise ValueError("primary and secondary emotion labels must be unique")
        if any(not tag.strip() for tag in self.product_tags):
            raise ValueError("product tags cannot be blank")
        return self


class EmotionAnalysisRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    provider: Provider
    api_key: SecretStr = Field(min_length=1, max_length=512)
    base_url: str = Field(min_length=8, max_length=500)
    model: str = Field(min_length=1, max_length=160)
    operation_id: str = Field(min_length=1, max_length=80)
    text: str = Field(min_length=1, max_length=500)
    match_mode: MatchMode

    _validate_base_url = field_validator("base_url")(validate_provider_base_url)


class EmotionAnalysisResponse(BaseModel):
    profile: EmotionProfile
    match_mode: MatchMode
    low_confidence: bool
    capacity_prompt_allowed: bool
    human_match_allowed: bool
    route: str


class ProviderTestRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    provider: Provider
    api_key: SecretStr = Field(min_length=1, max_length=512)
    base_url: str = Field(min_length=8, max_length=500)
    model: str = Field(min_length=1, max_length=160)
    operation_id: str = Field(min_length=1, max_length=80)

    _validate_base_url = field_validator("base_url")(validate_provider_base_url)


class ProviderTestResponse(BaseModel):
    provider: Provider
    status: str


class ErrorResponse(BaseModel):
    code: str
    message: str


class MatchJoinRequest(BaseModel):
    participant_id: str = Field(min_length=1, max_length=80)
    match_mode: MatchMode
    profile: EmotionProfile


class MatchJoinResponse(BaseModel):
    status: str
    match_mode: MatchMode
    target_id: str | None = None
    reason: str | None = None
    fallback_available_at: float | None = None
    demo_mode: bool = False


class MatchStatusResponse(MatchJoinResponse):
    fallback_options: list[str] = Field(default_factory=list)


class AIConversationRequest(BaseModel):
    provider: Provider
    api_key: SecretStr = Field(min_length=1, max_length=512)
    base_url: str = Field(min_length=8, max_length=500)
    model: str = Field(min_length=1, max_length=160)
    profile: EmotionProfile
    match_mode: MatchMode
    message: str = Field(default="", max_length=500)
    round: int = Field(default=0, ge=0, le=3)
    source: str = Field(default="insight", max_length=32)

    _validate_base_url = field_validator("base_url")(validate_provider_base_url)


class AIConversationResponse(BaseModel):
    reply: str
    profile: EmotionProfile
    route: str
    round: int
    complete: bool
    identity_type: str = "ai_companion"
