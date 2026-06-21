from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Settings:
    database_path: Path
    allowed_origins: frozenset[str]
    openai_base_url: str
    anthropic_base_url: str
    provider_timeout_seconds: float
    openai_model: str
    anthropic_model: str

    @classmethod
    def from_env(cls) -> "Settings":
        origins = os.getenv(
            "VIBECHAT_ALLOWED_ORIGINS",
            "http://localhost:3000,http://127.0.0.1:3000",
        )
        return cls(
            database_path=Path(
                os.getenv("VIBECHAT_DATABASE_PATH", "./vibechat-runtime.sqlite3")
            ),
            allowed_origins=frozenset(
                origin.strip() for origin in origins.split(",") if origin.strip()
            ),
            openai_base_url=os.getenv(
                "VIBECHAT_OPENAI_BASE_URL", "https://api.openai.com"
            ).rstrip("/"),
            anthropic_base_url=os.getenv(
                "VIBECHAT_ANTHROPIC_BASE_URL", "https://api.anthropic.com"
            ).rstrip("/"),
            provider_timeout_seconds=float(
                os.getenv("VIBECHAT_PROVIDER_TIMEOUT_SECONDS", "10")
            ),
            openai_model=os.getenv("VIBECHAT_OPENAI_MODEL", "gpt-5.5"),
            anthropic_model=os.getenv(
                "VIBECHAT_ANTHROPIC_MODEL", "claude-sonnet-4-6"
            ),
        )
