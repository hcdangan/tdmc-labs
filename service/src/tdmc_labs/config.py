"""Runtime configuration loaded from environment variables / .env."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Typed application settings.

    Values are read from the process environment first, then from a local
    ``.env`` file (see ``service/.env.example``).
    """

    model_config = SettingsConfigDict(
        # Local service/.env wins; the repo-root .env is a convenient fallback.
        env_file=(".env", "../.env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "tdmc-labs"
    environment: str = "local"
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    log_level: str = "INFO"

    # LLM endpoint settings (LongCat 2.5 by default).
    llm_api_format: str = "openai"  # "openai" | "anthropic"
    llm_base_url: str = ""
    llm_api_key: str = ""
    llm_model: str = "LongCat-2.5"
    llm_judge_model: str | None = None
    llm_timeout_seconds: float = 180.0
    llm_temperature: float = 0.0

    # Results at or above this judge confidence are accepted automatically.
    judge_confidence_threshold: float = 0.80

    max_upload_bytes: int = 25 * 1024 * 1024
    upload_dir: Path = Path("tmp/uploads")

    # Display-only PII redaction switch: 1 = enabled, 0 = disabled (default).
    pii_redaction: bool = False

    # Comma-separated list in .env, e.g. CORS_ORIGINS=http://localhost:3000
    cors_origins: str = "*"

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    @property
    def resolved_judge_model(self) -> str:
        """Judge model, falling back to the extraction model."""
        return self.llm_judge_model or self.llm_model

    @property
    def llm_configured(self) -> bool:
        return bool(self.llm_base_url and self.llm_api_key)


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return a process-wide cached :class:`Settings` instance."""
    return Settings()


def reset_settings_cache() -> None:
    """Clear the cached settings (used by tests)."""
    get_settings.cache_clear()
